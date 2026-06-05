import os
from groq import Groq

_client: Groq | None = None


def get_client() -> Groq:
    global _client
    if _client is None:
        _client = Groq(api_key=os.getenv("GROQ_API_KEY"))
    return _client


def summarise_sources(query: str, results: list[dict]) -> str:
    """
    Summarise ranked search results into a single coherent answer
    referencing the provided sources — powered by Groq (llama-3.3-70b-versatile).
    """
    if not results:
        return "No relevant results found for your query."

    sources_text = "\n\n".join(
        f"[{i+1}] {r.get('title', '')}\n{r.get('content', '')[:400]}"
        for i, r in enumerate(results)
    )

    prompt = f"""You are a helpful research assistant. Using only the sources below,
write a concise, accurate answer (3-5 sentences) to this query:

Query: {query}

Sources:
{sources_text}

Rules:
- Reference sources by number e.g. [1], [2]
- Do not add information not in the sources
- Be direct and factual
"""

    try:
        client = get_client()
        completion = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            max_tokens=512,
            messages=[
                {"role": "user", "content": prompt},
            ],
        )
        return completion.choices[0].message.content.strip()
    except Exception as e:
        return f"Could not generate summary: {str(e)}"
