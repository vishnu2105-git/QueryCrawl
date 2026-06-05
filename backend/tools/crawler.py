import os
from tavily import TavilyClient

_client: TavilyClient | None = None


def get_client() -> TavilyClient:
    global _client
    if _client is None:
        _client = TavilyClient(api_key=os.getenv("TAVILY_API_KEY"))
    return _client


def crawl_job_pages(urls: list[str]) -> dict[str, str]:
    """
    Fetch full page content for a list of job URLs using Tavily Extract.
    Returns a dict mapping url -> full raw_content (cleaned text).
    Falls back to empty string for any URL that fails.
    """
    if not urls:
        return {}

    client = get_client()
    url_content: dict[str, str] = {}

    # Tavily extract supports batches; send up to 5 at once
    batch_size = 5
    for i in range(0, len(urls), batch_size):
        batch = urls[i: i + batch_size]
        try:
            response = client.extract(urls=batch)
            for result in response.get("results", []):
                url_content[result["url"]] = result.get("raw_content", "")
        except Exception:
            # If extract fails for a batch, leave those URLs with empty content
            for url in batch:
                url_content.setdefault(url, "")

    return url_content
