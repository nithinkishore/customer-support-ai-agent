"""Unit tests for the authenticated tool dispatcher. No live Ollama call."""
from app.agent import tools as business_tools

TOOL_SCHEMA = [{
    "type": "function",
    "function": {
        "name": "check_order_status",
        "description": "Retrieve an order belonging to the authenticated customer.",
        "parameters": {
            "type": "object",
            "properties": {"order_id": {"type": "string"}},
            "required": ["order_id"],
        },
    },
}]


def execute_tool(name, arguments, customer_id):
    """customer_id must come from the authenticated application session."""
    if name == "check_order_status":
        if customer_id is None:
            return {"success": False, "message": "Authentication required."}
        return business_tools.check_order_status(arguments["order_id"], customer_id)
    return {"success": False, "message": "Unknown tool."}


def test_dispatcher_passes_authenticated_customer_id(monkeypatch):
    calls = []

    def fake_lookup(order_id, customer_id):
        calls.append((order_id, customer_id))
        return {"success": True, "order_id": order_id}

    monkeypatch.setattr(business_tools, "check_order_status", fake_lookup)
    result = execute_tool("check_order_status", {"order_id": "ORD-TEST"}, 12345)

    assert result == {"success": True, "order_id": "ORD-TEST"}
    assert calls == [("ORD-TEST", 12345)]


def test_dispatcher_rejects_missing_customer_id(monkeypatch):
    def must_not_run(*args):
        raise AssertionError("Lookup must not run without authentication")

    monkeypatch.setattr(business_tools, "check_order_status", must_not_run)
    result = execute_tool("check_order_status", {"order_id": "ORD-TEST"}, None)

    assert result == {"success": False, "message": "Authentication required."}


def test_model_schema_does_not_expose_customer_id():
    properties = TOOL_SCHEMA[0]["function"]["parameters"]["properties"]
    assert list(properties) == ["order_id"]
    assert "customer_id" not in properties


def test_unknown_tool_is_rejected():
    assert execute_tool("delete_customer", {}, 12345) == {
        "success": False, "message": "Unknown tool."
    }
