from sentence_transformers import SentenceTransformer, util

_model: SentenceTransformer | None = None


def get_model() -> SentenceTransformer:
    global _model
    if _model is None:
        _model = SentenceTransformer("all-MiniLM-L6-v2")
    return _model


def rank_results(query: str, results: list[dict], top_k: int = 5) -> list[dict]:
    """
    Re-rank search results by cosine similarity between the query
    and each result's title + full content.
    Returns top_k results sorted by descending similarity score,
    with _score attached for downstream use.
    """
    if not results:
        return []

    model = get_model()
    query_embedding = model.encode(query, convert_to_tensor=True)

    scored = []
    for result in results:
        # Use as much content as possible for a better relevance signal
        text = " ".join(filter(None, [
            result.get("title", ""),
            result.get("content", ""),
            result.get("snippet", ""),
        ]))
        emb = model.encode(text[:1000], convert_to_tensor=True)
        score = float(util.cos_sim(query_embedding, emb)[0][0])
        scored.append({**result, "_score": score})

    scored.sort(key=lambda x: x["_score"], reverse=True)
    return scored[:top_k]
