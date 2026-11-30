
import re
from functools import lru_cache

import os

from dotenv import load_dotenv
from groq import Groq
from ollama import Client as OllamaClient

from app.agent.intent_classifier import classify_intent
from app.agent.tools import check_order_status
from app.agent.langgraph_agent.state import CustomerSupportState


# Load local .env values. On Streamlit Cloud, secrets are read separately below.
load_dotenv()


def get_groq_api_key():
    """Read the Groq key from environment variables or Streamlit Secrets."""
    api_key = os.getenv("GROQ_API_KEY")
    if api_key:
        return api_key

    # Streamlit Cloud exposes configured secrets through st.secrets.
    # Catch errors so this module can also be imported outside Streamlit.
    try:
        import streamlit as st
        return st.secrets.get("GROQ_API_KEY")
    except Exception:
        return None


GROQ_API_KEY = get_groq_api_key()

# Use Groq when a key is configured (Streamlit Cloud or local .env).
# Otherwise use the local Ollama server for development.
if GROQ_API_KEY:
    groq_client = Groq(api_key=GROQ_API_KEY)
    ollama_client = None
    LLM_PROVIDER = "groq"
    MODEL = os.getenv("GROQ_MODEL", "openai/gpt-oss-120b")
else:
    groq_client = None
    ollama_client = OllamaClient(
        host=os.getenv("OLLAMA_HOST", "http://localhost:11434")
    )
    LLM_PROVIDER = "ollama"
    MODEL = os.getenv("OLLAMA_MODEL", "qwen3:4b")


@lru_cache(maxsize=1)
def initialize_rag():
    """Initialize the existing ChromaDB knowledge base."""

    from app.rag.knowledge_base import (
        index_knowledge_base,
        search_knowledge_base,
    )

    index_knowledge_base()

    return search_knowledge_base


SYSTEM_PROMPT = """
You are a professional e-commerce customer support agent.

Policy answering rules:
1. Answer only using the supplied policy context.
2. Never invent or assume policy details.
3. If the context does not explicitly answer the question,
   say that the information is unavailable.
4. Recommend contacting human customer support
   when information is unavailable.
5. Never claim to have processed a return, refund,
   or cancellation.
6. Be polite, concise and professional.
"""


def generate_policy_answer(messages):
    """Generate a policy answer using Groq in the cloud or Ollama locally."""
    if LLM_PROVIDER == "groq":
        result = groq_client.chat.completions.create(
            model=MODEL,
            messages=messages,
            temperature=0.2,
        )
        return result.choices[0].message.content

    result = ollama_client.chat(
        model=MODEL,
        messages=messages,
        options={"temperature": 0.2},
    )
    return result.message.content


def classification_node(state: CustomerSupportState):
    """Classify the customer's query."""

    result = classify_intent(
        state["query"],
        use_llm_fallback=False,
    )

    needs_clarification = result["needs_clarification"]

    return {
        "intent": result["primary_intent"],
        "needs_clarification": needs_clarification,
        "error": None,
        "response": (
            result["clarification_question"]
            if needs_clarification
            else ""
        ),
        "requires_human": False,
    }


def order_tracking_node(state: CustomerSupportState):
    """Retrieve order details for the authenticated customer."""

    query = state["query"]
    customer_id = state["customer_id"]

    match = re.search(r"\bORD\d+\b", query, re.IGNORECASE)

    if not match:
        return {
            "tool_result": None,
            "response": "Please provide your order ID, for example ORD1001.",
            "error": None,
            "requires_human": False,
        }

    order_id = match.group(0).upper()

    result = check_order_status(
        order_id=order_id,
        customer_id=customer_id,
    )

    if result.get("success"):
        response = (
            f"Your order {order_id} is currently "
            f"{result['order_status']}.\n"
            f"Product: {result['product_name']}\n"
            f"Delivery date: {result['delivery_date']}"
        )
    else:
        response = (
            "I couldn't find this order under your account. "
            "Please verify your order ID or contact customer support."
        )

    return {
        "tool_result": result,
        "response": response,
        "error": None,
        "requires_human": False,
    }


def policy_query_node(state: CustomerSupportState):
    """Retrieve policy context and generate an answer using Groq."""

    try:
        search_knowledge_base = initialize_rag()

        retrieved_chunks = search_knowledge_base(
            state["query"],
            top_k=3,
        )

        if not retrieved_chunks:
            return {
                "tool_result": None,
                "response": (
                    "I couldn't find information answering your question "
                    "in the available policies. Please contact human "
                    "customer support for confirmation."
                ),
                "requires_human": True,
                "error": None,
            }

        context = "\n\n".join(retrieved_chunks)

        messages = [
            {
                "role": "system",
                "content": SYSTEM_PROMPT,
            },
            {
                "role": "system",
                "content": (
                    "Use only the following retrieved policy context. "
                    "If it does not explicitly answer the question, "
                    "explain that the information is unavailable and "
                    "recommend human support.\n\n"
                    f"POLICY CONTEXT:\n{context}"
                ),
            },
            {
                "role": "user",
                "content": state["query"],
            },
        ]

        answer = generate_policy_answer(messages)

        if not answer:
            raise RuntimeError("The LLM returned an empty response.")

        # Flag answers that indicate the knowledge base cannot confirm
        # the requested information and a human agent should assist.
        answer_lower = answer.lower().replace("’", "'").replace("‘", "'")
        unavailable_indicators = [
            "isn't available in our policy documents",
            "is not available in our policy documents",
            "not available in our policy documents",
            "isn't covered in our policy documents",
            "is not covered in our policy documents",
            "not covered in our policy documents",
            "isn't covered in our policy",
            "is not covered in our policy",
            "not covered in our policy",
            "information is unavailable",
            "information isn't available",
            "information is not available",
            "does not contain information",
            "doesn't contain information",
            "cannot provide details",
            "can't provide details",
            "not explicitly answer",
            "not explicitly mentioned",
            "not mentioned in our policy",
            "contact human customer support",
            "contact our human customer support",
            "contact our human support team",
            "please contact human support",
        ]

        requires_human = any(
            phrase in answer_lower
            for phrase in unavailable_indicators
        )

        return {
            "tool_result": {
                "retrieved_chunks": retrieved_chunks,
            },
            "response": answer,
            "requires_human": requires_human,
            "error": None,
        }

    except Exception as error:
        return {
            "tool_result": None,
            "response": (
                "I'm unable to access the policy knowledge base "
                "or generate an answer right now. Please contact "
                "human customer support."
            ),
            "requires_human": True,
            "error": str(error),
        }


def fallback_node(state: CustomerSupportState):
    """Handle unclear or unsupported requests."""

    if state.get("needs_clarification"):
        return {
            "response": (
                state.get("response")
                or "Could you please clarify your question?"
            ),
            "requires_human": False,
            "error": None,
        }

    return {
        "response": (
            "I couldn't identify the right support category "
            "for your question. Please provide more details "
            "or contact human customer support."
        ),
        "requires_human": True,
        "error": None,
    }
