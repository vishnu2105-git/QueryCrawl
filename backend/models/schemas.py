from pydantic import BaseModel, Field
from typing import Any


class QueryRequest(BaseModel):
    query: str
    session_id: str | None = None


class DynamicResult(BaseModel):
    """Unified schema for ANY scraped content (jobs, products, news, events, etc)"""
    title: str
    description: str | None = None
    source: str
    url: str
    snippet: str | None = None
    relevance_score: float | None = None

    # Job-specific fields (null if not a job)
    company: str | None = None
    location: str | None = None
    salary: str | None = None
    job_type: str | None = None
    requirements: list[str] | None = None

    # Catch-all for extra extracted fields based on dynamic schema (e.g., price, rating, date)
    raw_data: dict[str, Any] = Field(default_factory=dict)


class FinalResponse(BaseModel):
    intent: str                              # jobs, products, news, events, services, general
    plan_message: str | None = None          # Step 2: LLM's intro message about what it will search
    target_websites: list[str] | None = None # Step 2: websites LLM chose to scrape
    summary: str | None = None               # Step 4: overall summary of all gathered data
    results: list[DynamicResult]             # Unified dynamic results list
    action_prompt: str | None = None
    action_url: str | None = None
    total_sources_searched: int | None = None
