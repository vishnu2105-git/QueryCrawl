from tools.search import search_web
from tools.ranker import rank_results
from tools.summariser import summarise_sources
from models.schemas import Source, GeneralResult, FinalResponse


async def run_general_pipeline(query: str) -> FinalResponse:
    """
    General query pipeline:
    1. Web search via Tavily
    2. Re-rank by SBERT
    3. Summarise top sources via Gemini Flash
    4. Return FinalResponse with cited answer
    """
    # Step 1: Search
    raw_results = await search_web(query, max_results=8)

    if not raw_results:
        return FinalResponse(
            intent="general",
            results=GeneralResult(
                answer="No relevant results found for your query.",
                sources=[],
            ),
        )

    # Step 2: Re-rank
    ranked = rank_results(query, raw_results, top_k=5)

    # Step 3: Summarise
    answer = summarise_sources(query, ranked)

    # Step 4: Build Source models
    sources = [
        Source(
            title=r.get("title", "Source"),
            url=r.get("url", ""),
            snippet=r.get("content", "")[:150],
        )
        for r in ranked
    ]

    return FinalResponse(
        intent="general",
        results=GeneralResult(answer=answer, sources=sources),
    )
