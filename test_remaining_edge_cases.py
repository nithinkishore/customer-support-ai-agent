
import pytest

from app.agent import tools
from app.database import chat_repository


def test_order_lookup_handles_database_exception(monkeypatch):
    """Verify database errors are handled and sessions are closed."""

    class FakeDB:
        closed = False

        def query(self, model):
            raise RuntimeError("Simulated database failure")

        def close(self):
            self.closed = True

    fake_db = FakeDB()
    monkeypatch.setattr(tools, "SessionLocal", lambda: fake_db)

    result = tools.check_order_status("ORD1001", 2)

    assert result["success"] is False
    assert "Database error" in result["message"]
    assert "Simulated database failure" in result["message"]
    assert fake_db.closed is True


def test_owned_conversation_rejects_missing_customer():
    """Verify conversation ownership requires authentication."""

    with pytest.raises(PermissionError, match="Authentication required"):
        chat_repository._get_owned_conversation(
            db=None,
            conversation_id=1,
            customer_id=None,
        )


def test_save_message_rejects_missing_customer():
    """Verify messages cannot be saved without authentication."""

    with pytest.raises(PermissionError, match="Authentication required"):
        chat_repository.save_message(
            conversation_id=1,
            role="user",
            content="Test message",
            customer_id=None,
        )


def test_get_messages_rejects_missing_customer():
    """Verify chat history cannot be retrieved without authentication."""

    with pytest.raises(PermissionError, match="Authentication required"):
        chat_repository.get_conversation_messages(
            conversation_id=1,
            customer_id=None,
        )
