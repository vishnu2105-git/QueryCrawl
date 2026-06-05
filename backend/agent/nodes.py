"""
LangGraph agent nodes — fully dynamic, zero hardcoded intent branches.

Step 1 & 2 — plan_node:   LLM understands query → picks target websites → plan message
Step 3     — search_node:  Tavily scrapes LLM-chosen websites
Step 4a    — rank_node:    SBERT re-ranking
Step 4b+5  — respond_node: Extract → Summarize → Build top-N response for UI
"""
import os
import re
from groq import Groq
from agent.state import AgentState
from services.query_planner import plan_query
from tools.search import search_with_targets
from tools.ranker import rank_results
from tools.extractor import extract_jobs_from_results, get_source_name
from tools.summariser import summarise_sources
from models.schemas import DynamicResult, FinalResponse


# ── Step 1 & 2: Query Understanding + Plan ───────────────────────────────────

def plan_node(state: AgentState) -> AgentState:
    """
    LLM deeply understands the query, identifies use case,
    selects target websites to scrape, generates plan message.
    """
    try:
        plan = plan_query(state["query"])
        return {
            **state,
            "intent": plan["intent"],
            "use_case_summary": plan["use_case_summary"],
            "plan_message": plan["plan_message"],
            "target_websites": plan["target_websites"],
            "search_query": plan["search_query"],
        }
    except Exception as e:
        return {
            **state,
            "intent": "general",
            "use_case_summary": state["query"],
            "plan_message": f"Searching the web for: {state['query']}",
            "target_websites": [],
            "search_query": state["query"],
            "error": str(e),
        }


# ── Step 3: Scrape Target Websites via Tavily ────────────────────────────────

async def search_node(state: AgentState) -> AgentState:
    """
    Scrapes LLM-chosen websites using Tavily.
    Falls back to a broad Tavily search if no targets were selected.
    """
    try:
        query = state.get("search_query") or state["query"]
        target_websites = state.get("target_websites") or []
        results = await search_with_targets(query, target_websites, max_results=10)
        return {**state, "raw_results": results}
    except Exception as e:
        return {**state, "raw_results": [], "error": str(e)}


# ── Step 4a: Re-rank by Relevance ────────────────────────────────────────────

def rank_node(state: AgentState) -> AgentState:
    """Re-rank scraped results by SBERT cosine similarity."""
    try:
        ranked = rank_results(
            state.get("search_query") or state["query"],
            state["raw_results"],
            top_k=10,
        )
        return {**state, "ranked_results": ranked}
    except Exception as e:
        return {**state, "ranked_results": state["raw_results"][:10], "error": str(e)}


# ── Action prompt builder (dynamic, LLM-driven) ──────────────────────────────

def build_action_prompt(top_item: dict, intent: str, use_case: str) -> tuple[str | None, str | None]:
    """
    Ask the LLM to generate an appropriate action prompt for the top result.
    Completely dynamic — works for jobs, products, events, services, etc.
    No hardcoded intent checks.
    """
    try:
        groq = Groq(api_key=os.getenv("GROQ_API_KEY"))
        prompt = f"""The user was searching for: {use_case}
Intent: {intent}

Top result found:
- Title: {top_item.get("title", "")}
- Source: {top_item.get("source", "")}
- URL: {top_item.get("url", "")}
- Description: {top_item.get("description", "")}

Write a SHORT, friendly action prompt (1 sentence) encouraging the user to take action on this result.
Examples for reference (adapt style to the actual intent, do not copy these literally):
- Jobs: "Would you like to apply for [title] at [company]? I can open the application page."
- Products: "Would you like to view [product] on [site]? I can open the page for you."
- Events: "Want to register for [event]? I can open the registration page."
- News: "Would you like to read the full article? I can open it for you."

Return ONLY the action prompt sentence, nothing else."""

        completion = groq.chat.completions.create(
            model="llama-3.3-70b-versatile",
            max_tokens=80,
            messages=[{"role": "user", "content": prompt}],
        )
        action_prompt = completion.choices[0].message.content.strip()
        action_url = top_item.get("url")
        return action_prompt, action_url
    except Exception:
        return None, None


# ── Step 4b & 5: Extract → Summarize → Respond ───────────────────────────────

async def respond_node(state: AgentState) -> AgentState:
    """
    Unified response builder — no hardcoded intent branches.
    Works for jobs, products, news, events, services, or any other intent.

    1. Extract structured content from each scraped page (dynamic schema)
    2. Summarize all gathered data
    3. Build unified results list
    4. Generate action prompt via LLM
    5. Return FinalResponse to UI
    """
    try:
        ranked = state["ranked_results"]
        query = state.get("search_query") or state["query"]
        intent = state.get("intent", "general")
        use_case = state.get("use_case_summary") or query
        plan_message = state.get("plan_message")
        target_websites = state.get("target_websites") or []

        # Step 4b: Extract structured content from each page (fully dynamic)
        extracted = extract_jobs_from_results(
            ranked,
            intent=intent,
            use_case=use_case,
        )

        # Build DynamicResult objects from all extracted items
        dynamic_results = [
            DynamicResult(
                title=item["title"],
                description=item.get("description"),
                source=item["source"],
                url=item["url"],
                snippet=item.get("snippet"),
                relevance_score=item.get("_score"),
                company=item.get("company"),
                location=item.get("location"),
                salary=item.get("salary"),
                job_type=item.get("job_type"),
                requirements=item.get("requirements") or [],
                raw_data=item.get("raw_data") or {},
            )
            for item in extracted
        ]

        # Step 4: Summarize all gathered data across all sources
        summary = summarise_sources(
            query,
            [
                {
                    "title": item["title"],
                    "content": item.get("description") or item.get("snippet", ""),
                }
                for item in extracted
            ],
        )

        # Step 5: Generate dynamic action prompt for top result
        action_prompt = action_url = None
        if extracted:
            action_prompt, action_url = build_action_prompt(extracted[0], intent, use_case)

        response = FinalResponse(
            intent=intent,
            plan_message=plan_message,
            target_websites=target_websites,
            summary=summary,
            results=dynamic_results,
            action_prompt=action_prompt,
            action_url=action_url,
            total_sources_searched=len(state.get("raw_results", [])),
        )

        return {**state, "final_response": response.model_dump()}

    except Exception as e:
        return {**state, "error": str(e)}
