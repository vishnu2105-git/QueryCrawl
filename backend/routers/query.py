import json
import asyncio
from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse
from models.schemas import QueryRequest, FinalResponse
from agent.graph import weblens_graph

router = APIRouter()


@router.post("/query", response_model=FinalResponse)
async def query(request: QueryRequest):
    """
    Standard JSON endpoint. Runs the full agent pipeline and
    returns a structured FinalResponse.
    """
    try:
        initial_state = {
            "query": request.query,
            "intent": None,
            "raw_results": [],
            "ranked_results": [],
            "final_response": None,
            "error": None,
        }
        final_state = await weblens_graph.ainvoke(initial_state)

        if final_state.get("error"):
            raise HTTPException(status_code=500, detail=final_state["error"])

        if not final_state.get("final_response"):
            raise HTTPException(status_code=500, detail="Agent produced no response")

        return FinalResponse(**final_state["final_response"])

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/query/stream")
async def query_stream(request: QueryRequest):
    """
    SSE streaming endpoint. Emits progress events as each agent
    node completes, then sends the final result as the last event.
    """
    async def event_generator():
        try:
            initial_state = {
                "query": request.query,
                "intent": None,
                "use_case_summary": None,
                "plan_message": None,
                "target_websites": [],
                "search_query": None,
                "raw_results": [],
                "ranked_results": [],
                "summary": None,
                "final_response": None,
                "error": None,
            }

            # Emit progress as each node finishes
            async for event in weblens_graph.astream_events(
                initial_state, version="v1"
            ):
                kind = event.get("event")
                name = event.get("name", "")

                if kind == "on_chain_end" and name in ("intent", "search", "rank", "respond"):
                    progress_map = {
                        "intent": "Detecting intent...",
                        "search": "Searching the web...",
                        "rank": "Ranking results...",
                        "respond": "Building response...",
                    }
                    yield f"data: {json.dumps({'type': 'progress', 'message': progress_map[name]})}\n\n"
                    await asyncio.sleep(0)  # allow flush

            # Fetch final state and emit result
            final_state = await weblens_graph.ainvoke(initial_state)

            if final_state.get("error"):
                yield f"data: {json.dumps({'type': 'error', 'message': final_state['error']})}\n\n"
                return

            payload = json.dumps({"type": "result", "data": final_state["final_response"]})
            yield f"data: {payload}\n\n"
            yield "data: [DONE]\n\n"

        except Exception as e:
            yield f"data: {json.dumps({'type': 'error', 'message': str(e)})}\n\n"

    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "X-Accel-Buffering": "no",
        },
    )
