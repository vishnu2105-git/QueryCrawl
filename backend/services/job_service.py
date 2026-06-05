from tools.search import search_jobs
from tools.ranker import rank_results
from tools.extractor import extract_jobs_from_results
from models.schemas import JobResult, FinalResponse


async def run_job_pipeline(query: str) -> FinalResponse:
    """
    Full job search pipeline:
    1. Search job portals via Tavily
    2. Re-rank results by SBERT cosine similarity
    3. Crawl each job URL for full JD content
    4. Extract structured data (title, company, location, salary, job_type,
       description, requirements) via Groq
    5. Return FinalResponse with ranked jobs + action prompt
    """
    # Step 1: Search
    raw_results = await search_jobs(query, max_results=10)

    if not raw_results:
        return FinalResponse(
            intent="jobs",
            results=[],
            action_prompt="No job listings found. Try refining your query.",
        )

    # Step 2: Re-rank by semantic similarity
    ranked = rank_results(query, raw_results, top_k=5)

    # Step 3+4: Crawl pages & extract full JD fields
    extracted = extract_jobs_from_results(ranked)

    # Step 5: Build JobResult models with relevance scores
    job_results = [
        JobResult(
            title=j["title"],
            company=j.get("company"),
            location=j.get("location"),
            salary=j.get("salary"),
            job_type=j.get("job_type"),
            description=j.get("description"),
            requirements=j.get("requirements") or [],
            portal=j["portal"],
            url=j["url"],
            snippet=j.get("snippet"),
            relevance_score=j.get("_score"),
        )
        for j in extracted
    ]

    # Build action prompt from top result
    action_prompt = None
    action_url = None
    if job_results:
        top = job_results[0]
        company_part = f" at {top.company}" if top.company else ""
        location_part = f" ({top.location})" if top.location else ""
        salary_part = f" — {top.salary}" if top.salary else ""
        action_prompt = (
            f'Would you like to apply for "{top.title}"{company_part}{location_part}{salary_part} '
            f"on {top.portal}? I can open the application page for you."
        )
        action_url = top.url

    return FinalResponse(
        intent="jobs",
        results=job_results,
        action_prompt=action_prompt,
        action_url=action_url,
    )
