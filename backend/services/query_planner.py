"""
Step 1 & 2 of the workflow:
  - Use Groq LLM to deeply understand the user query
  - Identify the use case / intent
  - Dynamically select the best websites to scrape for this specific query
  - Generate a friendly plan message for the user
"""
import json
import re
import os
from groq import Groq

_client: Groq | None = None


def get_client() -> Groq:
    global _client
    if _client is None:
        _client = Groq(api_key=os.getenv("GROQ_API_KEY"))
    return _client


SYSTEM_PROMPT = """You are an intelligent web research planner.
Your job is to analyze a user's query, understand what they need, 
and decide the BEST specific websites to scrape for that query.

Always return a valid JSON object with these exact fields:
{
  "intent": "one of: jobs, products, news, events, services, reviews, general",
  "use_case_summary": "1 sentence describing what the user wants",
  "plan_message": "Friendly message: 'I found that you are looking for X. I will search the following top sources: [site1], [site2], [site3]...'",
  "target_websites": ["3 to 6 specific website domains most relevant to this query"],
  "search_query": "optimized search query string (improved from user's query)"
}

Website selection guidelines:
- JOBS: linkedin.com/jobs, indeed.com/viewjob, naukri.com/job-listings, wellfound.com/jobs, glassdoor.com/job-listing, internshala.com
- PRODUCTS/SHOPPING: amazon.com, flipkart.com, bestbuy.com, techradar.com, rtings.com, gsmarena.com
- NEWS: bbc.com/news, techcrunch.com, theverge.com, reuters.com, thehindu.com, ndtv.com
- EVENTS: eventbrite.com, meetup.com, townscript.com, allevents.in
- SERVICES: yelp.com, justdial.com, sulekha.com, urbancompany.com
- REVIEWS: reddit.com, trustpilot.com, g2.com, capterra.com
- RESEARCH/GENERAL: wikipedia.org, medium.com, dev.to, arxiv.org, stackoverflow.com

Pick websites most relevant to the SPECIFIC query, not just the category."""


def plan_query(user_query: str) -> dict:
    """
    Step 1: Use Groq LLM to understand the query, identify intent,
    and dynamically select the best target websites.

    Returns a dict with:
      - intent: str
      - use_case_summary: str
      - plan_message: str
      - target_websites: list[str]
      - search_query: str
    """
    try:
        client = get_client()
        completion = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            max_tokens=700,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": f'User query: "{user_query}"'},
            ],
        )
        raw = completion.choices[0].message.content.strip()
        raw = re.sub(r"```(?:json)?|```", "", raw).strip()
        data = json.loads(raw)

        # Validate required fields
        return {
            "intent": data.get("intent", "general"),
            "use_case_summary": data.get("use_case_summary", user_query),
            "plan_message": data.get("plan_message", f"Searching the web for: {user_query}"),
            "target_websites": data.get("target_websites", []),
            "search_query": data.get("search_query", user_query),
        }
    except Exception as e:
        # Fallback: keyword-based intent detection
        q = user_query.lower()
        job_keywords = ["job", "jobs", "hiring", "internship", "career", "vacancy", "recruit"]
        intent = "jobs" if any(k in q for k in job_keywords) else "general"
        return {
            "intent": intent,
            "use_case_summary": user_query,
            "plan_message": f"Searching the web for: {user_query}",
            "target_websites": [],
            "search_query": user_query,
        }
