"""
Step 3 of the workflow: Web scraping via Tavily.
Fully dynamic — uses only the target websites chosen by the LLM.
No hardcoded site lists, no intent-specific logic.
"""
import os
from tavily import TavilyClient

_client: TavilyClient | None = None


def get_client() -> TavilyClient:
    global _client
    if _client is None:
        _client = TavilyClient(api_key=os.getenv("TAVILY_API_KEY"))
    return _client


async def search_with_targets(
    query: str,
    target_websites: list[str],
    max_results: int = 10,
) -> list[dict]:
    """
    Scrape each LLM-chosen target website via Tavily individually,
    then merge and deduplicate results.

    If no target_websites are provided, performs a broad Tavily search
    without any site restrictions.
    """
    client = get_client()
    all_results: list[dict] = []
    seen_urls: set[str] = set()

    if target_websites:
        per_site = max(2, max_results // len(target_websites))
        for site in target_websites:
            try:
                resp = client.search(
                    query=f"{query} site:{site}",
                    max_results=per_site,
                    include_answer=False,
                    include_raw_content=False,
                    search_depth="advanced",
                )
                for r in resp.get("results", []):
                    if r.get("url") and r["url"] not in seen_urls:
                        seen_urls.add(r["url"])
                        all_results.append(r)
            except Exception:
                continue

    # Broad fallback if no targets given or too few results collected
    if len(all_results) < 3:
        try:
            resp = client.search(
                query=query,
                max_results=max_results,
                include_answer=False,
                include_raw_content=False,
                search_depth="advanced",
            )
            for r in resp.get("results", []):
                if r.get("url") and r["url"] not in seen_urls:
                    seen_urls.add(r["url"])
                    all_results.append(r)
        except Exception:
            pass

    return all_results[:max_results]
