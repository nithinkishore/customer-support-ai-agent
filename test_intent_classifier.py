
import pytest

from app.agent.intent_classifier import classify_intent


@pytest.mark.parametrize(
    "question, expected_intent",
    [
        ("Where is my order ORD1001?", "ORDER_TRACKING"),
        ("I want to return this product", "RETURN_REQUEST"),
        ("How long do refunds take?", "REFUND_QUERY"),
        ("How long does standard delivery take?", "DELIVERY_QUERY"),
        ("Can I cancel my order?", "CANCELLATION"),
        ("I need help with something else", "GENERAL_SUPPORT"),
        ("Do you offer a lifetime warranty?", "GENERAL_SUPPORT"),
    ],
)
def test_intent_classification(question, expected_intent):
    result = classify_intent(question, use_llm_fallback=False)

    assert result["primary_intent"] == expected_intent
    assert 0 <= result["confidence"] <= 1
    assert result["needs_clarification"] is False


def test_empty_message_requires_clarification():
    result = classify_intent("", use_llm_fallback=False)

    assert result["primary_intent"] == "GENERAL_SUPPORT"
    assert result["needs_clarification"] is True
    assert result["confidence"] == 0.0


def test_unknown_question_routes_to_general_support():
    result = classify_intent(
        "Do you sell gift cards?",
        use_llm_fallback=False,
    )

    assert result["primary_intent"] == "GENERAL_SUPPORT"
    assert result["needs_clarification"] is False
