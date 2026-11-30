
from app.agent.langgraph_agent.workflow import customer_support_graph


def create_test_state(query):
    return {
        "customer_id": 1,
        "customer_name": "Test Customer",
        "query": query,
        "intent": "",
        "needs_clarification": False,
        "tool_result": None,
        "response": "",
        "requires_human": False,
        "error": None,
    }


def test_order_tracking_routing():
    result = customer_support_graph.invoke(
        create_test_state("Where is my order ORD1001?")
    )

    print("\nORDER TRACKING TEST")
    print("Intent:", result["intent"])
    print("Response:", result["response"])

    assert result["intent"] == "ORDER_TRACKING"
    assert result["response"]


def test_general_support_routing():
    result = customer_support_graph.invoke(
        create_test_state("Can you help me?")
    )

    print("\nGENERAL SUPPORT TEST")
    print("Intent:", result["intent"])
    print("Response:", result["response"])

    assert result["intent"] == "GENERAL_SUPPORT"
    assert result["response"]


def test_clarification_handling():
    result = customer_support_graph.invoke(
        create_test_state("")
    )

    print("\nCLARIFICATION TEST")
    print("Response:", result["response"])

    assert result["needs_clarification"] is True
    assert result["response"]


if __name__ == "__main__":
    test_order_tracking_routing()
    test_general_support_routing()
    test_clarification_handling()

    print("\nAll LangGraph workflow tests passed!")
