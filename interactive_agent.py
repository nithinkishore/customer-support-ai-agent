import json
import re
from getpass import getpass

from ollama import Client

from app.agent.tools import check_order_status
from app.agent.auth import login_customer
from app.agent.intent_classifier import classify_intent


# 1. Connect to the same local Ollama model used by the CLI prototype.
client = Client(host="http://localhost:11434")
MODEL = "qwen3:4b"

# RAG is loaded lazily so the CLI can still show a useful error if its
# ChromaDB/embedding dependencies or policy document are unavailable.
_search_knowledge_base = None
_rag_initialization_error = None


def initialize_rag():
    """Index the existing policy document and return its ChromaDB search function."""
    global _search_knowledge_base, _rag_initialization_error

    if _search_knowledge_base is not None:
        return _search_knowledge_base

    if _rag_initialization_error is not None:
        raise RuntimeError(_rag_initialization_error)

    try:
        # This is the same module and API used by streamlit_app.py.
        from app.rag.knowledge_base import (
            index_knowledge_base,
            search_knowledge_base,
        )

        index_knowledge_base()
        _search_knowledge_base = search_knowledge_base
        return _search_knowledge_base

    except Exception as error:
        _rag_initialization_error = str(error)
        raise


# 2. Define the authenticated order lookup tool.
tools = [
    {
        "type": "function",
        "function": {
            "name": "check_order_status",
            "description": (
                "Retrieve actual order details from the SQLite database. "
                "Use this tool whenever a customer asks about a specific order."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "order_id": {
                        "type": "string",
                        "description": "Customer order ID",
                    }
                },
                "required": ["order_id"],
            },
        },
    }
]


def execute_tool(name, arguments, customer_id):
    """Execute tools using the customer ID from successful authentication only."""
    if name == "check_order_status":
        order_id = arguments.get("order_id")
        if not order_id:
            return {"success": False, "message": "Order ID is required."}

        # Do not remove this ownership check or accept customer_id from the LLM.
        return check_order_status(order_id, customer_id)

    return {"success": False, "message": "Unknown tool."}


SYSTEM_PROMPT = """
You are a professional e-commerce customer support agent.

Order tracking rules:
1. For a specific order, use check_order_status.
2. Never invent order details, tracking information, or delivery dates.
3. Only communicate order information returned by the database tool.
4. If an order is not found or access is denied, say so clearly.
5. Never reveal another customer's order information.

Policy and general support rules:
1. Answer policy questions only from the retrieved knowledge-base context.
2. Do not invent, assume, or infer policy details.
3. Missing information does not prove that a policy, product, service, or
   warranty does not exist.
4. If the retrieved context does not explicitly answer the question, say the
   information is unavailable and recommend contacting human support.
5. Do not claim to have processed a return, refund, or cancellation.
6. Be polite, concise, and professional.
"""


def ask_order_question(user_input, customer_id):
    """Ask Qwen to use the database tool for a specific order lookup."""
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": user_input},
    ]

    response = client.chat(
        model=MODEL,
        messages=messages,
        tools=tools,
    )

    tool_calls = response.message.tool_calls or []
    if not tool_calls:
        return response.message.content or (
            "I couldn't retrieve an order result. Please try again."
        )

    for tool_call in tool_calls:
        tool_name = tool_call.function.name
        arguments = tool_call.function.arguments or {}

        print(f"\n[AI TOOL REQUEST: {tool_name}]")
        print(f"[TOOL ARGUMENTS: {arguments}]")

        result = execute_tool(tool_name, arguments, customer_id)
        print(f"[DATABASE RESULT: {result}]")

        messages.append(response.message)
        messages.append(
            {
                "role": "tool",
                "name": tool_name,
                "content": json.dumps(result),
            }
        )

    final_response = client.chat(model=MODEL, messages=messages)
    return final_response.message.content or (
        "I checked the order, but couldn't generate a response. Please try again."
    )


def answer_policy_question(user_input):
    """Retrieve policy chunks from the existing ChromaDB knowledge base."""
    try:
        search_knowledge_base = initialize_rag()
        retrieved_chunks = search_knowledge_base(user_input, top_k=3)
    except Exception as error:
        print(f"[RAG ERROR: {error}]")
        return (
            "I'm unable to access the policy knowledge base right now. "
            "Please contact human customer support for assistance."
        )

    if not retrieved_chunks:
        return (
            "I couldn't find information that answers this question in the "
            "available customer-support policies. Please contact human support "
            "for confirmation."
        )

    context = "\n\n".join(retrieved_chunks)
    print(f"[RAG: Retrieved {len(retrieved_chunks)} policy chunk(s)]")

    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {
            "role": "system",
            "content": (
                "Retrieved customer-support policy context follows. Treat it as "
                "the only source of truth for policy answers. Answer only what "
                "the context explicitly supports. If it does not answer the "
                "question, say that the information is unavailable and direct "
                "the customer to human support. Do not make up contact details.\n\n"
                f"POLICY CONTEXT:\n{context}"
            ),
        },
        {"role": "user", "content": user_input},
    ]

    response = client.chat(model=MODEL, messages=messages)
    return response.message.content or (
        "I couldn't generate an answer from the available policy information. "
        "Please contact human support."
    )


def start_chat():
    print("\n" + "=" * 52)
    print("          CUSTOMER SUPPORT AI ASSISTANT")
    print("=" * 52)
    print("\nPlease log in to continue.")

    email = input("Email: ").strip()
    password = getpass("Password: ")

    login_result = login_customer(email, password)

    if not login_result.get("success"):
        print(
            "\nLogin failed:",
            login_result.get("message", "Invalid credentials."),
        )
        return

    # The customer ID comes only from successful database authentication.
    # It is never requested from the customer or accepted from the LLM.
    customer_id = login_result["customer_id"]
    customer_name = login_result.get("full_name", "Customer")

    print(f"\nWelcome, {customer_name}!")
    print(
        "You can ask about orders, returns, refunds, delivery, "
        "cancellations, and support policies."
    )
    print("Type 'exit' to end the conversation.\n")

    while True:
        user_input = input("You: ").strip()

        if user_input.lower() in {"exit", "quit", "bye"}:
            print("\nAI: Thank you for contacting customer support!")
            print("Have a great day!")
            break

        if not user_input:
            print("AI: Please enter your question.\n")
            continue

        try:
            intent_result = classify_intent(
                user_input,
                use_llm_fallback=False,
            )
            intent = intent_result["primary_intent"]
            confidence = intent_result["confidence"]

            print(
                f"\n[INTENT: {intent} | "
                f"CONFIDENCE: {confidence:.2f} | "
                f"METHOD: {intent_result['method']}]"
            )

            if intent_result["needs_clarification"]:
                answer = (
                    intent_result["clarification_question"]
                    or "Could you please clarify what you need help with?"
                )
            else:
                has_order_id = bool(
                    re.search(r"\bORD[0-9A-Z-]+\b", user_input, re.IGNORECASE)
                )

                # A specific order ID plus an order/delivery-status question
                # uses the database tool. Return/refund/cancellation policy
                # questions continue through RAG and are not executed as actions.
                if has_order_id and intent in {
                    "ORDER_TRACKING",
                    "DELIVERY_QUERY",
                }:
                    answer = ask_order_question(user_input, customer_id)

                elif intent == "ORDER_TRACKING":
                    answer = ask_order_question(user_input, customer_id)

                else:
                    # RETURN_REQUEST, REFUND_QUERY, DELIVERY_QUERY,
                    # CANCELLATION and GENERAL_SUPPORT use the same
                    # ChromaDB policy retrieval pipeline as Streamlit.
                    answer = answer_policy_question(user_input)

            print("\nAI:", answer)

        except Exception as error:
            print("\nAI: Sorry, I encountered an error.")
            print("Technical details:", error)

        print("\n" + "-" * 52 + "\n")


if __name__ == "__main__":
    start_chat()
