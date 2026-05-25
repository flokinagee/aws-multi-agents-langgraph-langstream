from typing import TypedDict, Annotated, Sequence
from langgraph.graph.message import add_messages
from langchain_core.messages import BaseMessage  

class AgentState(TypedDict):
    messages: Annotated[Sequence[BaseMessage], add_messages]
    request: str
    route: str
    route_reason: str
    skill_name: str
    skill_text: str
    plan: str
    triage: str
    rag_context: str
    mcp_data: str
    remediation: str
    final_answer: str