from app.agent.langgraph_agent.workflow import customer_support_graph


initial_state = {
    "customer_id": 2,
    "customer_name": "Nithin",
    "query": "Track my order ORD1001",
    "intent": "",
    "needs_clarification": False,
    "tool_result": None,
    "response": "",
    "requires_human": False,
    "error": None,
}


result = customer_support_graph.invoke(initial_state)

print("\n========== COMPLETE LANGGRAPH TEST ==========")
print("Intent:", result.get("intent"))
print("Response:", result.get("response"))
print("Tool Result:", result.get("tool_result"))
print("Requires Human:", result.get("requires_human"))
print("Error:", result.get("error"))
print("=============================================")
