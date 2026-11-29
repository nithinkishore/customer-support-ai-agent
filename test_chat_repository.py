"""Database-backed tests for customer-owned chat conversations."""
import uuid
import pytest

from app.database.connection import SessionLocal
from app.database.models import Customer, Conversation, ChatMessage
from app.database.chat_repository import (
    create_conversation, save_message, get_conversation_messages,
    get_all_conversations,
)


@pytest.fixture
def customer_id():
    db = SessionLocal()
    email = f"pytest-chat-{uuid.uuid4().hex}@example.test"
    customer = Customer(
        full_name="Pytest Chat Customer",
        email=email,
        password_hash="test-only-not-a-login-credential",
    )
    db.add(customer)
    db.commit()
    db.refresh(customer)
    customer_id = customer.id
    db.close()

    yield customer_id

    db = SessionLocal()
    conversation_ids = db.query(Conversation.id).filter(
        Conversation.customer_id == customer_id
    )
    db.query(ChatMessage).filter(
        ChatMessage.conversation_id.in_(conversation_ids)
    ).delete(synchronize_session=False)
    db.query(Conversation).filter(
        Conversation.customer_id == customer_id
    ).delete(synchronize_session=False)
    db.query(Customer).filter(Customer.id == customer_id).delete()
    db.commit()
    db.close()


def test_create_save_and_retrieve_conversation(customer_id):
    conversation_id = create_conversation(
        "Customer Support Test", customer_id=customer_id
    )
    assert isinstance(conversation_id, int)

    save_message(conversation_id, "user", "Where is my order?", customer_id)
    save_message(
        conversation_id, "assistant", "Please provide your order ID.", customer_id
    )

    assert get_conversation_messages(conversation_id, customer_id) == [
        {"role": "user", "content": "Where is my order?"},
        {"role": "assistant", "content": "Please provide your order ID."},
    ]
    assert any(
        item.id == conversation_id for item in get_all_conversations(customer_id)
    )


def test_create_conversation_requires_customer_id():
    with pytest.raises(ValueError, match="customer_id is required"):
        create_conversation("Unauthenticated conversation")


def test_customer_cannot_read_or_write_another_customers_conversation(customer_id):
    db = SessionLocal()
    other = Customer(
        full_name="Other Pytest Customer",
        email=f"pytest-other-{uuid.uuid4().hex}@example.test",
        password_hash="test-only-not-a-login-credential",
    )
    db.add(other)
    db.commit()
    db.refresh(other)
    other_id = other.id
    db.close()

    try:
        private_id = create_conversation("Private", customer_id=other_id)
        with pytest.raises(PermissionError):
            get_conversation_messages(private_id, customer_id)
        with pytest.raises(PermissionError):
            save_message(private_id, "user", "Unauthorized", customer_id)
    finally:
        db = SessionLocal()
        ids = db.query(Conversation.id).filter(Conversation.customer_id == other_id)
        db.query(ChatMessage).filter(
            ChatMessage.conversation_id.in_(ids)
        ).delete(synchronize_session=False)
        db.query(Conversation).filter(
            Conversation.customer_id == other_id
        ).delete(synchronize_session=False)
        db.query(Customer).filter(Customer.id == other_id).delete()
        db.commit()
        db.close()


def test_chat_repository_rejects_missing_customer_id():
    with pytest.raises(ValueError):
        create_conversation("No owner", customer_id=None)
    with pytest.raises(PermissionError):
        get_all_conversations(None)
