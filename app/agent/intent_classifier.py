"""Fast rule-based customer-support intent classifier."""

import re

INTENTS = (
    "ORDER_TRACKING",
    "RETURN_REQUEST",
    "REFUND_QUERY",
    "DELIVERY_QUERY",
    "CANCELLATION",
    "GENERAL_SUPPORT",
)

# Keep specific customer actions ahead of broad order-ID matching.
RULES = {
    "RETURN_REQUEST": [
        (r"\b(can|could) i return\b", 0.98),
        (r"\bhow (do|can) i return\b", 0.98),
        (r"\b(i want|i need|i would like) to return\b", 0.97),
        (r"\breturn\s+(my|the|this|an?)?\s*(order|item|product)\b", 0.96),
        (r"\bsend back\s+(my|the|this)?\s*(order|item|product)?\b", 0.95),
        (r"\breturn policy\b", 0.93),
    ],
    "CANCELLATION": [
        (r"\b(can|could) i cancel\b", 0.97),
        (r"\bcancel\s+(my|the)?\s*(order|purchase)\b", 0.97),
        (r"\bi want to cancel\b", 0.97),
        (r"\bcancellation\b", 0.91),
    ],
    "REFUND_QUERY": [
        (r"\brefunds?\b", 0.95),
        (r"\bmoney back\b", 0.95),
        (r"\bwhen will i get (my )?money\b", 0.94),
        (r"\bhow long (does|do) refunds? take\b", 0.96),
    ],
    "DELIVERY_QUERY": [
        (r"\bdelivery (time|date|status|policy)\b", 0.94),
        (r"\bhow long (does|will) .*delivery take\b", 0.96),
        (r"\bwhen will (my )?(order|package) arrive\b", 0.95),
        (r"\bshipping (time|status|policy)\b", 0.93),
    ],
    "ORDER_TRACKING": [
        (r"\bwhere is my order\b", 0.96),
        (r"\btrack(ing)? (my )?order\b", 0.96),
        (r"\border status\b", 0.94),
        (r"\bORD[0-9A-Z-]+\b", 0.90),
    ],
    "GENERAL_SUPPORT": [
        (r"\bhow can i contact (customer )?support\b", 0.97),
        (r"\b(contact|reach|get in touch with) (customer )?support\b", 0.96),
        (r"\bspeak to (a )?(human|person|agent|representative)\b", 0.97),
        (r"\blive (chat|agent|support)\b", 0.94),
        (r"\bcustomer service\b", 0.92),
        # General product and service policy questions should reach RAG.
        (r"\b(warranty|guarantee|lifetime|covered|coverage)\b", 0.90),
        (r"\b(policy|policies|terms and conditions)\b", 0.88),
        (r"\bhelp (me|please)\b", 0.82),
    ],
}


def _result(
    primary,
    intents,
    confidence,
    clarify=False,
    question=None,
    method="rules",
):
    return {
        "primary_intent": primary,
        "intents": intents,
        "confidence": round(max(0.0, min(1.0, confidence)), 2),
        "needs_clarification": clarify,
        "clarification_question": question,
        "method": method,
    }


def classify_intent(user_text, client=None, model=None, use_llm_fallback=False):
    """Classify one customer message and return intent metadata."""
    if not isinstance(user_text, str) or not user_text.strip():
        return _result(
            "GENERAL_SUPPORT",
            ["GENERAL_SUPPORT"],
            0.0,
            True,
            "Could you please tell me what you need help with?",
            "fallback",
        )

    text = re.sub(r"\s+", " ", user_text.lower()).strip()
    scores = {}

    for intent, patterns in RULES.items():
        matches = [
            score
            for pattern, score in patterns
            if re.search(pattern, text, re.IGNORECASE)
        ]
        if matches:
            scores[intent] = max(matches)

    if scores:
        ranked = sorted(scores.items(), key=lambda item: item[1], reverse=True)
        primary, confidence = ranked[0]
        secondary = [
            name
            for name, score in ranked[1:]
            if score >= 0.90 and confidence - score <= 0.06
        ]
        return _result(primary, [primary] + secondary, confidence)

    return _result(
        "GENERAL_SUPPORT",
        ["GENERAL_SUPPORT"],
        0.40,
        False,
        None,
        "fallback",
    )
