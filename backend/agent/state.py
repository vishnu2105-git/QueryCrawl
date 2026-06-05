from typing import TypedDict


class AgentState(TypedDict):
    query: str

    # Step 1 — LLM query understanding
    intent: str | None                  # jobs, products, news, events, services, general
    use_case_summary: str | None        # brief description of what user is looking for
    plan_message: str | None            # LLM's friendly intro: "I'll search X across..."
    target_websites: list[str]          # websites LLM chose to scrape
    search_query: str | None            # refined search query from LLM

    # Step 3 — search & scrape
    raw_results: list[dict]

    # Step 4 — ranking + summarize
    ranked_results: list[dict]
    summary: str | None                 # overall summary of all gathered data

    # Step 5 — final output
    final_response: dict | None
    error: str | None
