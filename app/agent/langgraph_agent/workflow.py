
from langgraph.graph import StateGraph, START, END

from app.agent.langgraph_agent.state import CustomerSupportState
from app.agent.langgraph_agent.nodes import (
    classification_node,
    order_tracking_node,
    policy_query_node,
    fallback_node,
)


def route_by_intent(state: CustomerSupportState):
    if state.get("needs_clarification", False):
        return "fallback"

    intent = state.get("intent", "")

    if intent == "ORDER_TRACKING":
        return "order_tracking"

    policy_intents = {
        "RETURN_REQUEST",
        "REFUND_QUERY",
        "DELIVERY_QUERY",
        "CANCELLATION",
        "GENERAL_SUPPORT",
    }

    if intent in policy_intents:
        return "policy_query"

    return "fallback"


def build_customer_support_graph():
    workflow = StateGraph(CustomerSupportState)

    workflow.add_node("classification", classification_node)
    workflow.add_node("order_tracking", order_tracking_node)
    workflow.add_node("policy_query", policy_query_node)
    workflow.add_node("fallback", fallback_node)

    workflow.add_edge(START, "classification")

    workflow.add_conditional_edges(
        "classification",
        route_by_intent,
        {
            "order_tracking": "order_tracking",
            "policy_query": "policy_query",
            "fallback": "fallback",
        },
    )

    workflow.add_edge("order_tracking", END)
    workflow.add_edge("policy_query", END)
    workflow.add_edge("fallback", END)

    return workflow.compile()


customer_support_graph = build_customer_support_graph()
