from langchain_openai import ChatOpenAI
from langchain_core.messages import SystemMessage
from .state import AgentState
from .router import RouterSchema
from .utils.skills import load_skill
from .utils.rag import make_rag_retriever
from .utils.mcp_tools import run_mcp_sync
from langchain_core.messages import ToolMessage
from langchain_core.messages import AIMessage
from dotenv import load_dotenv
import os

from my_agent import state 
load_dotenv()

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
tools = []  # Define your tools here, e.g. [tool1, tool2]
llm = ChatOpenAI(model=OPENAI_MODEL, temperature=0)
retriever = make_rag_retriever()

def orchestrator_node(state: AgentState):
    print(f"[orchestrator] request={state['request']}")
    router_llm = llm.with_structured_output(RouterSchema)
    prompt = f"""
            Route the request.
            Use:
            - triage_only when it is mostly classification or clarification.
            - rag when local documents are enough.
            - mcp when live tool data is needed.
            - rag_mcp when both retrieval and live tools are needed.
            - remediation when the user wants action steps.
            - final only when the answer is already complete.

            User request:
            {state["request"]}
            """
    result = router_llm.invoke([SystemMessage(content=prompt)])
    return {
        "route": result.route,
        "route_reason": result.reason,
        "plan": f"Route={result.route}; Reason={result.reason}",
        "skill_name": "triage",
        "skill_text": load_skill("triage"),
        'messages': [AIMessage(content=result.content)],
    }

def triage_node(state: AgentState):
    print("[triage] classifying request")
    prompt = f"""
            {state["skill_text"]}

            Classify the request and assess urgency.

            Request:
            {state["request"]}

            Route reason:
            {state["route_reason"]}
            """
    resp = llm.invoke([SystemMessage(content=prompt)])
    return {"triage": resp.content, "messages": [AIMessage(content=resp.content)], "skill_name": "rag_research", "skill_text": load_skill("rag_research")}


def rag_node(state: AgentState):
    print("[rag] retrieving docs")
    docs = retriever.invoke(state["request"])
    context = "\n\n".join([d.page_content for d in docs])
    prompt = f"""
            {state["skill_text"]}

            Use retrieved context only.

            Request:
            {state["request"]}

            Retrieved context:
            {context}
            """
    resp = llm.invoke([SystemMessage(content=prompt)])
    return {"rag_context": resp.content, "messages": [ToolMessage(content=resp.content)], "skill_name": "mcp_tools", "skill_text": load_skill("mcp_tools")}
def mcp_node(state: AgentState):
    print("[mcp] running MCP tools")
    data = run_mcp_sync()
    return {"mcp_data": data, "messages": [ToolMessage(content=data)], "skill_name": "remediation", "skill_text": load_skill("remediation")}
def remediation_node(state: AgentState):
    prompt = f"""
            {state["skill_text"]}

            Propose safe next steps.

            Request:
            {state["request"]}

            Triage:
            {state["triage"]}

            RAG:
            {state["rag_context"]}

            MCP:
            {state["mcp_data"]}
            """
    resp = llm.invoke([SystemMessage(content=prompt)])
    return {"remediation": resp.content, "messages": [AIMessage(content=resp.content)], "skill_name": "final_answer", "skill_text": load_skill("final_answer")}

def final_node(state: AgentState):
    prompt = f"""
            {state["skill_text"]}

            Write the final answer.

            Request:
            {state["request"]}

            Route:
            {state["route"]}

            Reason:
            {state["route_reason"]}

            Plan:
            {state["plan"]}

            Triage:
            {state["triage"]}

            RAG:
            {state["rag_context"]}

            MCP:
            {state["mcp_data"]}

            Remediation:
            {state["remediation"]}
            """
    resp = llm.invoke([SystemMessage(content=prompt)])
    return {"final_answer": resp.content, "messages": [AIMessage(content=resp.content)]}