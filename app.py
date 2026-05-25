# from langchain_core.messages import HumanMessage
# from my_agent.agent import build_graph
# from my_agent.utils.skills import load_skill

# def print_stream(stream):
#     for s in stream:
#         print("\n--- STREAM EVENT ---")
#         print(s)

#         if isinstance(s, dict) and "messages" in s and s["messages"]:
#             message = s["messages"][-1]
#             if isinstance(message, tuple):
#                 print(message)
#             else:
#                 message.pretty_print()

# def main():
#     app = build_graph()
#     user_request = input("Enter request: ").strip()
#     # inputs = {"messages": [("user", user_request)]}
#     result = app.invoke({
#         "messages": [HumanMessage(content=user_request)],
#         "request": user_request,
#         "route": "",
#         "route_reason": "",
#         "skill_name": "triage",
#         "skill_text": load_skill("triage"),
#         "plan": "",
#         "triage": "",
#         "rag_context": "",
#         "mcp_data": "",
#         "remediation": "",
#         "final_answer": "",
#     })
#     print("\n=== FINAL ANSWER ===\n")
#     print(result["final_answer"])


# if __name__ == "__main__":
#     main()

from langchain_core.messages import HumanMessage
from my_agent.agent import build_graph
from my_agent.utils.skills import load_skill
from langchain_core.messages import AIMessage, ToolMessage, HumanMessage

def print_stream(stream):
    print(type(stream))
    print(stream)
    for s in stream:
        print(f"Stream event: {s}")
        if not isinstance(s, dict):
            print(s)
            continue

        messages = s.get("messages", [])
        if not messages:
            print(s)
            continue

        for msg in messages:
            if isinstance(msg, AIMessage):
                print("\n=== AI MESSAGE ===")
                msg.pretty_print()
            elif isinstance(msg, ToolMessage):
                print("\n=== TOOL MESSAGE ===")
                msg.pretty_print()
            elif isinstance(msg, HumanMessage):
                print("\n=== HUMAN MESSAGE ===")
                msg.pretty_print()
            else:
                print("\n=== OTHER MESSAGE ===")
                print(msg)


def main():
    app = build_graph()
    user_request = input("Enter request: ").strip()
    #Why is checkout latency high for APAC users, and what should I do next?

    inputs = {
        "messages": [HumanMessage(content=user_request)],
        "request": user_request,
        "route": "",
        "route_reason": "",
        "skill_name": "triage",
        "skill_text": load_skill("triage"),
        "plan": "",
        "triage": "",
        "rag_context": "",
        "mcp_data": "",
        "remediation": "",
        "final_answer": "",
    }

    print_stream(app.stream(inputs, stream_mode="values"))

if __name__ == "__main__":
    main()