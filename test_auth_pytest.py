import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database.connection import Base
import app.agent.auth as auth


@pytest.fixture
def test_db(monkeypatch):
    """Give each test an isolated in-memory SQLite database."""
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    TestingSessionLocal = sessionmaker(
        autocommit=False,
        autoflush=False,
        bind=engine,
    )
    Base.metadata.create_all(bind=engine)

    # auth.py uses this session factory; replace it only for this test.
    monkeypatch.setattr(auth, "SessionLocal", TestingSessionLocal)

    yield

    Base.metadata.drop_all(bind=engine)
    engine.dispose()


def test_hash_password_does_not_store_plain_text():
    password = "Test@12345"

    hashed = auth.hash_password(password)

    assert hashed != password
    assert auth.verify_password(password, hashed) is True


def test_verify_password_rejects_wrong_password():
    hashed = auth.hash_password("Correct@123")

    assert auth.verify_password("Wrong@123", hashed) is False


def test_register_customer_success(test_db):
    result = auth.register_customer(
        full_name="Test Customer",
        email="test.customer@example.com",
        password="Test@12345",
    )

    assert result["success"] is True
    assert result["customer_id"] is not None
    assert result["full_name"] == "Test Customer"
    assert result["email"] == "test.customer@example.com"


def test_register_customer_normalizes_email(test_db):
    result = auth.register_customer(
        full_name="Test Customer",
        email="  TEST.CUSTOMER@EXAMPLE.COM  ",
        password="Test@12345",
    )

    assert result["success"] is True
    assert result["email"] == "test.customer@example.com"


def test_register_customer_rejects_duplicate_email(test_db):
    first = auth.register_customer(
        full_name="First Customer",
        email="duplicate@example.com",
        password="Test@12345",
    )
    second = auth.register_customer(
        full_name="Second Customer",
        email=" DUPLICATE@example.com ",
        password="Other@12345",
    )

    assert first["success"] is True
    assert second["success"] is False
    assert second["message"] == "Email is already registered."


def test_login_customer_success_with_normalized_email(test_db):
    auth.register_customer(
        full_name="Test Customer",
        email="customer@example.com",
        password="Test@12345",
    )

    result = auth.login_customer(
        email="  CUSTOMER@EXAMPLE.COM ",
        password="Test@12345",
    )

    assert result["success"] is True
    assert result["customer_id"] is not None
    assert result["full_name"] == "Test Customer"
    assert result["email"] == "customer@example.com"


def test_login_customer_rejects_wrong_password(test_db):
    auth.register_customer(
        full_name="Test Customer",
        email="customer@example.com",
        password="Test@12345",
    )

    result = auth.login_customer(
        email="customer@example.com",
        password="Wrong@12345",
    )

    assert result == {
        "success": False,
        "message": "Invalid email or password.",
    }


def test_login_customer_rejects_unknown_email(test_db):
    result = auth.login_customer(
        email="unknown@example.com",
        password="Test@12345",
    )

    assert result == {
        "success": False,
        "message": "Invalid email or password.",
    }
