"""
Dynamic content extractor — no hardcoded websites, domains, or patterns.
Works for ANY website returned by the scraper.

The LLM (Groq) dynamically:
  1. Determines the source/portal name from any URL
  2. Classifies whether a URL is an individual item page or a listing/category page
  3. Extracts individual item URLs from listing pages
  4. Parses structured content from any individual item page
     (jobs, products, news articles, events, services — based on intent)
"""
import json
import re
import os
from urllib.parse import urlparse
from groq import Groq
from tools.crawler import crawl_job_pages   # generic page crawler

_client: Groq | None = None


def get_client() -> Groq:
    global _client
    if _client is None:
        _client = Groq(api_key=os.getenv("GROQ_API_KEY"))
    return _client


# ── Helpers ──────────────────────────────────────────────────────────────────

def get_source_name(url: str) -> str:
    """
    Dynamically derive a human-readable source name from any URL.
    No hardcoded domain list — just parses the hostname.
    e.g. 'https://www.linkedin.com/jobs/view/123' → 'LinkedIn'
         'https://obscure-tech-blog.io/article/x'  → 'Obscure Tech Blog'
    """
    try:
        host = urlparse(url).hostname or ""
        # Remove www. prefix
        host = re.sub(r"^www\.", "", host)
        # Take the primary domain name (before first dot)
        name = host.split(".")[0]
        # Title-case it
        return name.replace("-", " ").replace("_", " ").title()
    except Exception:
        return "Web Source"


def _call_groq(prompt: str, max_tokens: int = 600) -> str:
    """Helper: call Groq and return raw text content."""
    client = get_client()
    completion = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        max_tokens=max_tokens,
        messages=[{"role": "user", "content": prompt}],
    )
    return completion.choices[0].message.content.strip()


def _parse_json(raw: str) -> dict | list | None:
    """Strip markdown fences and parse JSON."""
    raw = re.sub(r"```(?:json)?|```", "", raw).strip()
    try:
        return json.loads(raw)
    except Exception:
        return None


# ── Phase 1: Classify URLs dynamically ───────────────────────────────────────

def classify_url(url: str, snippet: str, intent: str, use_case: str) -> str:
    """
    Ask the LLM to classify a URL as either:
      'individual' — points to a single specific item (one job, one product, one article)
      'listing'    — points to a search/category/aggregation page with many items

    Returns 'individual' or 'listing'.
    """
    prompt = f"""Classify this URL as either "individual" or "listing".

Context:
- User is looking for: {use_case}
- Intent category: {intent}

URL: {url}
Page snippet: {snippet[:300]}

Rules:
- "individual" = the URL points to ONE specific item (one job posting, one product page, one article, one event)
  Examples: /viewjob?jk=abc, /jobs/view/12345, /product/iphone-16, /article/title-slug
- "listing" = the URL points to a search results page, category page, or aggregated list
  Examples: /jobs?q=python, /search?keyword=iphone, /category/tech-news, /q-remote-jobs.html

Return ONLY one word: individual OR listing"""

    try:
        result = _call_groq(prompt, max_tokens=10).strip().lower()
        return "individual" if "individual" in result else "listing"
    except Exception:
        # Conservative fallback: treat as listing if URL has obvious search params
        return "listing" if any(p in url for p in ["?q=", "/search", "/jobs?", "q-"]) else "individual"


# ── Phase 2: Extract individual item URLs from listing pages ─────────────────

def extract_item_urls_from_listing(
    listing_url: str,
    page_content: str,
    intent: str,
    use_case: str,
    max_items: int = 3,
) -> list[str]:
    """
    Given the crawled content of ANY listing/search/category page,
    use the LLM to extract individual item URLs relevant to the user's query.
    Works for job boards, e-commerce, news sites, event platforms — anything.
    """
    prompt = f"""You are a URL extractor.

The user is looking for: {use_case}
Intent: {intent}

From this page's content, extract up to {max_items} URLs that each point to a SINGLE specific item
(e.g. one job posting, one product, one article, one event — NOT search/category/listing pages).

The URLs must be complete (starting with http/https). If relative paths are found, ignore them.
Return ONLY a JSON array of URL strings: ["https://...", "https://..."]
If none found, return: []

Source page URL: {listing_url}
Page content:
{page_content[:3500]}"""

    try:
        raw = _call_groq(prompt, max_tokens=400)
        parsed = _parse_json(raw)
        if isinstance(parsed, list):
            return [u for u in parsed if isinstance(u, str) and u.startswith("http")][:max_items]
    except Exception:
        pass
    return []


# ── Phase 3: Parse structured content from any individual page ───────────────

def parse_page_content(
    url: str,
    page_content: str,
    intent: str,
    use_case: str,
) -> dict:
    """
    Use the LLM to extract structured data from ANY individual item page.
    The schema adapts based on intent — jobs, products, news, events, etc.
    """
    if intent == "jobs":
        schema = """{
  "title": "job title string",
  "company": "company name or null",
  "location": "location string or null (e.g. 'New York, NY • Remote', 'Remote')",
  "salary": "salary string or null (e.g. '$150,000/year', '₹12 LPA')",
  "job_type": "employment type or null ('Full-time', 'Part-time', 'Contract', 'Internship')",
  "description": "3-5 sentence summary of the role and responsibilities",
  "requirements": ["key requirement 1", "key requirement 2", "...max 8 items"]
}"""
    elif intent == "products":
        schema = """{
  "title": "product name",
  "brand": "brand or null",
  "price": "price string or null",
  "rating": "rating string or null",
  "description": "2-4 sentence summary of the product",
  "key_features": ["feature 1", "feature 2", "...max 6 items"]
}"""
    elif intent in ("news", "general", "reviews", "research"):
        schema = """{
  "title": "article/page title",
  "author": "author name or null",
  "published_date": "date string or null",
  "description": "3-5 sentence summary of the content",
  "key_points": ["key point 1", "key point 2", "...max 6 items"]
}"""
    elif intent == "events":
        schema = """{
  "title": "event name",
  "organizer": "organizer or null",
  "date": "event date/time string or null",
  "location": "venue or 'Online' or null",
  "price": "ticket price or 'Free' or null",
  "description": "2-4 sentence summary of the event"
}"""
    elif intent == "services":
        schema = """{
  "title": "service name",
  "provider": "provider/business name or null",
  "location": "location or null",
  "price": "price/rate or null",
  "rating": "rating or null",
  "description": "2-4 sentence summary of the service"
}"""
    else:
        schema = """{
  "title": "page/item title",
  "source": "source name or null",
  "description": "3-5 sentence summary of the content",
  "key_points": ["key point 1", "key point 2", "...max 6 items"]
}"""

    prompt = f"""You are a data extraction assistant.

The user is looking for: {use_case}
Intent: {intent}

Extract structured information from this page.
Return ONLY a JSON object matching this schema — no markdown, no explanation:

{schema}

Page URL: {url}
Page content:
{page_content[:4000]}"""

    try:
        raw = _call_groq(prompt, max_tokens=1000)
        parsed = _parse_json(raw)
        if isinstance(parsed, dict):
            return parsed
    except Exception:
        pass
    return {}


# ── Main entrypoint ───────────────────────────────────────────────────────────

def extract_jobs_from_results(
    results: list[dict],
    intent: str = "jobs",
    use_case: str = "",
) -> list[dict]:
    """
    Fully dynamic two-phase extraction pipeline for ANY website:

    Phase 1 — Classify each URL (individual item page vs listing/search page).
               Crawl listing pages → LLM extracts individual item URLs.

    Phase 2 — Crawl individual item pages → LLM extracts structured content.
               Works for jobs, products, news, events, services, or any other content.
    """
    if not results:
        return []

    if not use_case:
        use_case = f"searching for {intent}"

    # ── Phase 1: Classify URLs ────────────────────────────────────────────
    individual_entries: list[dict] = []
    listing_entries: list[dict] = []

    for r in results:
        url = r.get("url", "")
        if not url:
            continue

        snippet = r.get("content", "")[:300]
        url_type = classify_url(url, snippet, intent, use_case)

        entry = {
            "url": url,
            "source": get_source_name(url),   # dynamic, no hardcoding
            "snippet": r.get("content", "")[:200],
            "_score": r.get("_score", 0.0),
        }

        if url_type == "individual":
            individual_entries.append(entry)
        else:
            listing_entries.append(entry)

    # ── Phase 1b: Crawl listing pages → extract individual item URLs ──────
    if listing_entries:
        listing_urls = [e["url"] for e in listing_entries]
        crawled_listings = crawl_job_pages(listing_urls)

        seen_individual = {e["url"] for e in individual_entries}
        for entry in listing_entries:
            content = crawled_listings.get(entry["url"], "")
            if not content:
                continue
            item_urls = extract_item_urls_from_listing(
                entry["url"], content, intent, use_case, max_items=2
            )
            for iu in item_urls:
                if iu not in seen_individual:
                    seen_individual.add(iu)
                    individual_entries.append({
                        "url": iu,
                        "source": get_source_name(iu),
                        "snippet": entry["snippet"],
                        "_score": entry["_score"],
                    })

    # Fallback: if still nothing, use listing pages as-is
    if not individual_entries:
        individual_entries = [
            {**e, "source": get_source_name(e["url"])}
            for e in listing_entries[:5]
        ]

    # Deduplicate and cap at 5
    seen: set[str] = set()
    unique: list[dict] = []
    for e in individual_entries:
        if e["url"] not in seen:
            seen.add(e["url"])
            unique.append(e)
    unique = unique[:5]

    # ── Phase 2: Crawl individual pages → parse structured content ────────
    page_urls = [e["url"] for e in unique]
    crawled_pages = crawl_job_pages(page_urls)

    enriched: list[dict] = []
    for entry in unique:
        url = entry["url"]
        content = crawled_pages.get(url, "")

        # LLM parses structured data from any website dynamically
        data = parse_page_content(url, content, intent, use_case) if content else {}

        # Build a normalized output dict that works for any intent
        enriched.append({
            # Common fields
            "title": data.get("title") or entry.get("snippet", "")[:80] or url,
            "description": data.get("description"),
            "source": entry["source"],          # dynamic, not from a hardcoded map
            "url": url,
            "snippet": entry.get("snippet", ""),
            "_score": entry.get("_score", 0.0),

            # Jobs-specific (null for other intents)
            "company": data.get("company"),
            "location": data.get("location"),
            "salary": data.get("salary"),
            "job_type": data.get("job_type"),
            "requirements": data.get("requirements") or [],

            # Products/events/services extras stored in raw_data
            "raw_data": {k: v for k, v in data.items()
                         if k not in ("title", "description", "company",
                                      "location", "salary", "job_type", "requirements")},
        })

    return enriched
