# WebLens Backend

FastAPI + LangGraph intelligent web crawler and answer agent.

## Setup

```bash
cd backend
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env            # fill in your API keys
```

## Run

```bash
uvicorn main:app --reload --port 8000
```

## API Endpoints

| Method | Path | Description |
|--------|------|-------------|
| GET | /health | Health check |
| POST | /api/query | Full pipeline, returns JSON |
| POST | /api/query/stream | SSE streaming with progress events |

## POST /api/query — Request body

```json
{
  "query": "Find me remote Python developer jobs posted this week",
  "session_id": "optional-string"
}
```

## POST /api/query — Response (jobs intent)

```json
{
  "intent": "jobs",
  "results": [
    {
      "title": "Senior Python Developer",
      "company": "Acme Corp",
      "portal": "LinkedIn",
      "url": "https://linkedin.com/jobs/...",
      "snippet": "..."
    }
  ],
  "action_prompt": "Would you like to apply for \"Senior Python Developer\" at Acme Corp on LinkedIn?",
  "action_url": "https://linkedin.com/jobs/..."
}
```

## POST /api/query — Response (general intent)

```json
{
  "intent": "general",
  "results": {
    "answer": "The best budget mechanical keyboards right now are... [1][2]",
    "sources": [
      { "title": "Tom's Hardware Review", "url": "https://...", "snippet": "..." }
    ]
  },
  "action_prompt": null,
  "action_url": null
}
```

## Project Structure

```
backend/
├── main.py                  # App init, CORS, route registration
├── requirements.txt
├── .env.example
├── models/
│   └── schemas.py           # Pydantic data models
├── agent/
│   ├── graph.py             # LangGraph compiled graph
│   ├── nodes.py             # Node functions (intent, search, rank, respond)
│   └── state.py             # AgentState TypedDict
├── tools/
│   ├── search.py            # Tavily web + job search
│   ├── ranker.py            # SBERT re-ranker
│   ├── extractor.py         # Claude-based job data extraction
│   └── summariser.py        # Gemini Flash summarisation
├── services/
│   ├── intent_service.py    # Claude Haiku intent classification
│   ├── job_service.py       # Job pipeline orchestrator
│   └── general_service.py   # General query pipeline orchestrator
└── routers/
    └── query.py             # /api/query + /api/query/stream
```
