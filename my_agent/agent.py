from langgraph.graph import StateGraph, START, END
from .state import AgentState
from .nodes import orchestrator_node, triage_node, rag_node, mcp_node, remediation_node, final_node

def route_after_orchestrator(state: AgentState) -> str:
    return state["route"]

def route_after_triage(state: AgentState) -> str:
    if state["route"] == "triage_only":
        return "final"
    return state["route"]

def route_after_rag(state: AgentState) -> str:
    if state["route"] == "rag_mcp":
        return "mcp"
    return "remediation"

def route_after_mcp(state: AgentState) -> str:
    return "remediation"

def build_graph():
    graph = StateGraph(AgentState)
    graph.add_node("orchestrator", orchestrator_node)
    graph.add_node("triage", triage_node)
    graph.add_node("rag", rag_node)
    graph.add_node("mcp", mcp_node)
    graph.add_node("remediation", remediation_node)
    graph.add_node("final", final_node)

    graph.add_edge(START, "orchestrator")
    graph.add_conditional_edges(
        "orchestrator",
        route_after_orchestrator,
        {
            "triage_only": "triage",
            "rag": "rag",
            "mcp": "mcp",
            "rag_mcp": "rag",
            "remediation": "remediation",
            "final": "final",
        },
    )
    graph.add_conditional_edges(
        "triage",
        route_after_triage,
        {
            "rag": "rag",
            "mcp": "mcp",
            "rag_mcp": "rag",
            "remediation": "remediation",
            "final": "final",
        },
    )
    graph.add_conditional_edges(
        "rag",
        route_after_rag,
        {
            "mcp": "mcp",
            "remediation": "remediation",
        },
    )
    graph.add_conditional_edges(
        "mcp",
        route_after_mcp,
        {
            "remediation": "remediation",
        },
    )
    graph.add_edge("remediation", "final")
    graph.add_edge("final", END)
    return graph.compile()