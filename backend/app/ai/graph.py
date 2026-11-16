from typing import TypedDict, List, Dict, Any
from langgraph.graph import StateGraph, END
from app.ai.nodes import triage_node, retrieve_knowledge_node, generate_response_node


class AgentState(TypedDict):
    messages: List[Dict[str, Any]]
    category: str
    context: List[Dict[str, Any]]
    response: str


def create_resolve_graph():
    workflow = StateGraph(AgentState)

    workflow.add_node("triage", triage_node)
    workflow.add_node("retrieve", retrieve_knowledge_node)
    workflow.add_node("respond", generate_response_node)

    workflow.set_entry_point("triage")
    workflow.add_edge("triage", "retrieve")
    workflow.add_edge("retrieve", "respond")
    workflow.add_edge("respond", END)

    return workflow.compile()

