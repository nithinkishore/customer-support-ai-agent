from types import SimpleNamespace

import pytest

from app.agent.langgraph_agent import nodes
from app.agent.langgraph_agent.workflow import build_customer_support_graph


def make_state(query="Track my order ORD1001", customer_id=2):
    """Return a complete LangGraph state for tests."""
    return {
        "customer_id": customer_id,
        "customer_name": "Test Customer",
        "query": query,
        "intent": "",
        "needs_clarification": False,
        "tool_result": None,
        "response": "",
        "requires_human": False,
        "error": None,
    }


def mock_classification(intent, needs_clarification=False, question="Could you clarify?"):
    """Build the shape returned by the real intent classifier."""
    return {
        "primary_intent": intent,
        "intents": [intent] if intent else [],
        "confidence": 1.0,
        "needs_clarification": needs_clarification,
        "clarification_question": question,
        "method": "test",
    }


def test_order_tracking_workflow_success(monkeypatch):
    monkeypatch.setattr(
        nodes,
        "classify_intent",
        lambda query, use_llm_fallback=False: mock_classification("ORDER_TRACKING"),
    )
    monkeypatch.setattr(
        nodes,
        "check_order_status",
        lambda order_id, customer_id: {
            "success": True,
            "order_id": order_id,
            "customer_name": "Test Customer",
            "product_name": "Laptop",
            "order_status": "Shipped",
            "delivery_date": "2026-11-22",
        },
    )

    graph = build_customer_support_graph()
    result = graph.invoke(make_state())

    assert result["intent"] == "ORDER_TRACKING"
    assert "ORD1001" in result["response"]
    assert "Shipped" in result["response"]
    assert "Laptop" in result["response"]
    assert result["tool_result"]["success"] is True
    assert result["requires_human"] is False
    assert result["error"] is None


def test_order_tracking_passes_authenticated_customer_id(monkeypatch):
    calls = []

    monkeypatch.setattr(
        nodes,
        "classify_intent",
        lambda query, use_llm_fallback=False: mock_classification("ORDER_TRACKING"),
    )

    def fake_order_lookup(order_id, customer_id):
        calls.append((order_id, customer_id))
        return {"success": False, "message": "Order not found or access denied."}

    monkeypatch.setattr(nodes, "check_order_status", fake_order_lookup)

    graph = build_customer_support_graph()
    result = graph.invoke(make_state(customer_id=27))

    assert calls == [("ORD1001", 27)]
    assert "couldn't find this order" in result["response"].lower()
    assert result["requires_human"] is False


def test_order_tracking_missing_order_id(monkeypatch):
    monkeypatch.setattr(
        nodes,
        "classify_intent",
        lambda query, use_llm_fallback=False: mock_classification("ORDER_TRACKING"),
    )

    def unexpected_lookup(**kwargs):
        pytest.fail("Order lookup should not run when no order ID is supplied.")

    monkeypatch.setattr(nodes, "check_order_status", unexpected_lookup)

    graph = build_customer_support_graph()
    result = graph.invoke(make_state(query="Where is my order?"))

    assert "provide your order id" in result["response"].lower()
    assert result["tool_result"] is None


def test_order_id_regex_does_not_match_plain_word_order(monkeypatch):
    monkeypatch.setattr(
        nodes,
        "classify_intent",
        lambda query, use_llm_fallback=False: mock_classification("ORDER_TRACKING"),
    )

    def unexpected_lookup(**kwargs):
        pytest.fail("A lookup must not happen for the word ORDER alone.")

    monkeypatch.setattr(nodes, "check_order_status", unexpected_lookup)

    graph = build_customer_support_graph()
    result = graph.invoke(make_state(query="Where is my order?"))

    assert "provide your order id" in result["response"].lower()


def test_policy_rag_workflow_success(monkeypatch):
    retrieved = ["Returns are accepted within 7 days of delivery."]
    monkeypatch.setattr(
        nodes,
        "classify_intent",
        lambda query, use_llm_fallback=False: mock_classification("RETURN_REQUEST"),
    )
    monkeypatch.setattr(
        nodes,
        "initialize_rag",
        lambda: (lambda query, top_k=3: retrieved),
    )
    monkeypatch.setattr(
        nodes.client,
        "chat",
        lambda model, messages: SimpleNamespace(
            message=SimpleNamespace(
                content="Customers can request a return within 7 days of delivery."
            )
        ),
    )

    graph = build_customer_support_graph()
    result = graph.invoke(make_state(query="What is your return policy?"))

    assert result["intent"] == "RETURN_REQUEST"
    assert "7 days" in result["response"]
    assert result["tool_result"]["retrieved_chunks"] == retrieved
    assert result["requires_human"] is False
    assert result["error"] is None


def test_policy_query_escalates_when_no_chunks_are_retrieved(monkeypatch):
    monkeypatch.setattr(
        nodes,
        "classify_intent",
        lambda query, use_llm_fallback=False: mock_classification("GENERAL_SUPPORT"),
    )
    monkeypatch.setattr(
        nodes,
        "initialize_rag",
        lambda: (lambda query, top_k=3: []),
    )

    def unexpected_chat(**kwargs):
        pytest.fail("LLM should not be called when retrieval returns no chunks.")

    monkeypatch.setattr(nodes.client, "chat", unexpected_chat)

    graph = build_customer_support_graph()
    result = graph.invoke(make_state(query="Do you provide lifetime warranty?"))

    assert result["requires_human"] is True
    assert "human" in result["response"].lower()
    assert result["error"] is None


def test_policy_query_escalates_when_answer_indicates_missing_information(monkeypatch):
    monkeypatch.setattr(
        nodes,
        "classify_intent",
        lambda query, use_llm_fallback=False: mock_classification("GENERAL_SUPPORT"),
    )
    monkeypatch.setattr(
        nodes,
        "initialize_rag",
        lambda: (lambda query, top_k=3: ["General returns policy text."]),
    )
    monkeypatch.setattr(
        nodes.client,
        "chat",
        lambda model, messages: SimpleNamespace(
            message=SimpleNamespace(
                content=(
                    "The available policy context does not explicitly mention "
                    "warranty information. Please contact human customer support."
                )
            )
        ),
    )

    graph = build_customer_support_graph()
    result = graph.invoke(make_state(query="Do you provide lifetime warranty?"))

    assert result["requires_human"] is True
    assert result["error"] is None


def test_policy_query_handles_rag_or_llm_exception(monkeypatch):
    monkeypatch.setattr(
        nodes,
        "classify_intent",
        lambda query, use_llm_fallback=False: mock_classification("REFUND_QUERY"),
    )

    def broken_rag():
        raise RuntimeError("Test RAG failure")

    monkeypatch.setattr(nodes, "initialize_rag", broken_rag)

    graph = build_customer_support_graph()
    result = graph.invoke(make_state(query="When will I receive my refund?"))

    assert result["requires_human"] is True
    assert "unable to access" in result["response"].lower()
    assert "Test RAG failure" in result["error"]


def test_clarification_routes_to_fallback_without_rag(monkeypatch):
    monkeypatch.setattr(
        nodes,
        "classify_intent",
        lambda query, use_llm_fallback=False: mock_classification(
            "GENERAL_SUPPORT",
            needs_clarification=True,
            question="Could you provide more details?",
        ),
    )

    def unexpected_rag():
        pytest.fail("RAG should not run for a clarification request.")

    monkeypatch.setattr(nodes, "initialize_rag", unexpected_rag)

    graph = build_customer_support_graph()
    result = graph.invoke(make_state(query=""))

    assert result["needs_clarification"] is True
    assert result["response"] == "Could you provide more details?"
    assert result["requires_human"] is False


def test_unknown_intent_routes_to_human_fallback(monkeypatch):
    monkeypatch.setattr(
        nodes,
        "classify_intent",
        lambda query, use_llm_fallback=False: mock_classification("UNKNOWN_INTENT"),
    )

    graph = build_customer_support_graph()
    result = graph.invoke(make_state(query="A request outside supported categories"))

    assert result["requires_human"] is True
    assert "couldn't identify" in result["response"].lower()


def test_classification_node_uses_rules_without_llm_fallback(monkeypatch):
    calls = []

    def fake_classifier(query, use_llm_fallback=False):
        calls.append((query, use_llm_fallback))
        return mock_classification("ORDER_TRACKING")

    monkeypatch.setattr(nodes, "classify_intent", fake_classifier)

    result = nodes.classification_node(make_state())

    assert calls == [("Track my order ORD1001", False)]
    assert result["intent"] == "ORDER_TRACKING"
    assert result["needs_clarification"] is False
