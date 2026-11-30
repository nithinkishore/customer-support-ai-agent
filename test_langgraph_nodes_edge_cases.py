from types import SimpleNamespace

from app.agent.langgraph_agent import nodes


def test_initialize_rag_imports_and_indexes_knowledge_base(monkeypatch):
    """Cover the lazy import, indexing call, and returned search function."""
    from app.rag import knowledge_base

    calls = []

    def fake_index():
        calls.append("indexed")

    def fake_search(query, top_k=3):
        return ["sample policy"]

    monkeypatch.setattr(knowledge_base, "index_knowledge_base", fake_index)
    monkeypatch.setattr(knowledge_base, "search_knowledge_base", fake_search)

    # Ensure this test exercises initialization instead of a previous cached result.
    nodes.initialize_rag.cache_clear()
    try:
        search_function = nodes.initialize_rag()

        assert search_function is fake_search
        assert calls == ["indexed"]

        # The lru_cache should prevent repeated indexing.
        assert nodes.initialize_rag() is fake_search
        assert calls == ["indexed"]
    finally:
        nodes.initialize_rag.cache_clear()


def test_policy_query_escalates_when_llm_returns_empty_response(monkeypatch):
    """An empty model response must be treated as an error and escalated."""
    monkeypatch.setattr(
        nodes,
        "initialize_rag",
        lambda: (lambda query, top_k=3: ["Returns are accepted within 7 days."]),
    )
    # The Groq SDK uses client.chat.completions.create(...).
    # Return the same response shape that the SDK normally returns.
    fake_response = SimpleNamespace(
        choices=[
            SimpleNamespace(
                message=SimpleNamespace(content="")
            )
        ]
    )

    def fake_create(**kwargs):
        return fake_response

    monkeypatch.setattr(
        nodes.client.chat.completions,
        "create",
        fake_create,
    )

    state = {
        "customer_id": 2,
        "customer_name": "Test Customer",
        "query": "What is your return policy?",
        "intent": "RETURN_REQUEST",
        "needs_clarification": False,
        "tool_result": None,
        "response": "",
        "requires_human": False,
        "error": None,
    }

    result = nodes.policy_query_node(state)

    assert result["tool_result"] is None
    assert result["requires_human"] is True
    assert "unable to access" in result["response"].lower()
    assert result["error"] == "The LLM returned an empty response."
