from langgraph.graph import StateGraph, END, START
from agent.state import AgentState
from agent.nodes import plan_node, search_node, rank_node, respond_node


def build_graph():
    """
    Build the QueryCrawl LangGraph agent.

    Workflow:
      plan   → Step 1 & 2: LLM understands query, picks target websites
      search → Step 3:     Scrapes target websites via Tavily
      rank   → Step 4a:    SBERT re-ranking
      respond→ Step 4b+5:  Summarize + build top-10 links response
    """
    graph = StateGraph(AgentState)

    graph.add_node("plan", plan_node)
    graph.add_node("search", search_node)
    graph.add_node("rank", rank_node)
    graph.add_node("respond", respond_node)

    graph.add_edge(START, "plan")
    graph.add_edge("plan", "search")
    graph.add_edge("search", "rank")
    graph.add_edge("rank", "respond")
    graph.add_edge("respond", END)

    return graph.compile()


weblens_graph = build_graph()
