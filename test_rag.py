
import hashlib
import pytest

from app.rag import knowledge_base as kb


class FakeArray:
    def __init__(self, values):
        self.values = values

    def tolist(self):
        return self.values


class FakeModel:
    def __init__(self):
        self.calls = []

    def encode(self, texts, **kwargs):
        self.calls.append(texts)
        return FakeArray([[0.1, 0.2, 0.3] for _ in texts])


class FakeCollection:
    def __init__(self):
        self.metadata = {}
        self.ids = []
        self.documents = []
        self.last_query = None

    def count(self):
        return len(self.ids)

    def get(self):
        return {"ids": self.ids.copy()}

    def delete(self, ids):
        self.ids = [i for i in self.ids if i not in ids]
        self.documents = [
            d for i, d in zip(self.ids, self.documents)
        ]

    def upsert(self, ids, documents, embeddings):
        self.ids = list(ids)
        self.documents = list(documents)

    def modify(self, metadata):
        self.metadata = metadata

    def query(self, query_embeddings, n_results):
        self.last_query = {
            "query_embeddings": query_embeddings,
            "n_results": n_results,
        }
        return {"documents": [["Return policy information"]]}


def test_split_into_chunks():
    result = kb.split_into_chunks(
        "one two three four five",
        chunk_size=3,
        overlap=1
    )

    assert result == [
        "one two three",
        "three four five",
        "five"
    ]


def test_empty_document_returns_no_chunks():
    assert kb.split_into_chunks("") == []


def test_load_policy_document(monkeypatch, tmp_path):
    policy = tmp_path / "support_policies.md"
    policy.write_text("Test policy content", encoding="utf-8")

    monkeypatch.setattr(kb, "POLICY_FILE", policy)

    assert kb.load_policy_document() == "Test policy content"


def test_missing_policy_document(monkeypatch, tmp_path):
    missing_file = tmp_path / "missing.md"
    monkeypatch.setattr(kb, "POLICY_FILE", missing_file)

    with pytest.raises(FileNotFoundError):
        kb.load_policy_document()


def test_index_rejects_empty_document(monkeypatch):
    monkeypatch.setattr(kb, "load_policy_document", lambda: "")

    with pytest.raises(ValueError):
        kb.index_knowledge_base()


def test_index_knowledge_base(monkeypatch):
    fake_collection = FakeCollection()
    fake_model = FakeModel()

    monkeypatch.setattr(kb, "collection", fake_collection)
    monkeypatch.setattr(kb, "get_embedding_model", lambda: fake_model)
    monkeypatch.setattr(
        kb,
        "load_policy_document",
        lambda: "Return policy information"
    )

    count = kb.index_knowledge_base()

    assert count == 1
    assert fake_collection.count() == 1
    assert fake_collection.documents == [
        "Return policy information"
    ]
    assert "policy_hash" in fake_collection.metadata


def test_index_skips_unchanged_document(monkeypatch):
    document = "Return policy information"
    document_hash = hashlib.sha256(
        document.encode("utf-8")
    ).hexdigest()

    fake_collection = FakeCollection()
    fake_collection.ids = ["policy_0"]
    fake_collection.documents = [document]
    fake_collection.metadata = {"policy_hash": document_hash}

    fake_model = FakeModel()

    monkeypatch.setattr(kb, "collection", fake_collection)
    monkeypatch.setattr(kb, "get_embedding_model", lambda: fake_model)
    monkeypatch.setattr(
        kb,
        "load_policy_document",
        lambda: document
    )

    count = kb.index_knowledge_base()

    assert count == 1
    assert fake_model.calls == []


def test_search_returns_empty_when_collection_is_empty(monkeypatch):
    fake_collection = FakeCollection()
    fake_model = FakeModel()

    monkeypatch.setattr(kb, "collection", fake_collection)
    monkeypatch.setattr(kb, "get_embedding_model", lambda: fake_model)

    assert kb.search_knowledge_base("Return policy") == []
    assert fake_model.calls == []


def test_search_retrieves_relevant_documents(monkeypatch):
    fake_collection = FakeCollection()
    fake_collection.ids = ["policy_0", "policy_1"]

    fake_model = FakeModel()

    monkeypatch.setattr(kb, "collection", fake_collection)
    monkeypatch.setattr(kb, "get_embedding_model", lambda: fake_model)

    results = kb.search_knowledge_base(
        "How many days do customers have to return a product?"
    )

    assert results == ["Return policy information"]
    assert fake_collection.last_query["n_results"] == 2
