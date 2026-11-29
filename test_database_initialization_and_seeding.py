
import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import init_db, seed_db
from app.database.connection import Base
from app.database.models import Customer, Order


@pytest.fixture
def test_db(monkeypatch):
    """Create an isolated in-memory database for each test."""

    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )

    Base.metadata.create_all(bind=engine)

    TestingSession = sessionmaker(
        bind=engine,
        autoflush=False,
        autocommit=False,
    )

    db = TestingSession()

    monkeypatch.setattr(seed_db, "SessionLocal", lambda: db)

    customer = Customer(
        full_name="Nithin Kishore R S",
        email="nithinkishore.36@gmail.com",
        password_hash="test-password-hash",
    )

    db.add(customer)
    db.commit()

    yield db

    db.close()
    engine.dispose()


def test_database_initialization(monkeypatch, capsys):
    """Verify that database tables are initialized."""

    called = {}

    def fake_create_all(bind):
        called["bind"] = bind

    monkeypatch.setattr(
        init_db.Base.metadata,
        "create_all",
        fake_create_all,
    )

    init_db.initialize_database()

    assert called["bind"] is init_db.engine

    output = capsys.readouterr().out
    assert "Database initialized successfully!" in output
    assert "All database tables created successfully!" in output


def test_seed_orders_inserts_three_orders(test_db, capsys):
    """Verify that three sample orders are inserted."""

    seed_db.seed_orders()

    orders = test_db.query(Order).order_by(Order.order_id).all()

    assert len(orders) == 3

    assert [order.order_id for order in orders] == [
        "ORD1001",
        "ORD1002",
        "ORD1003",
    ]

    assert all(order.customer_id == 1 for order in orders)

    assert all(
        order.customer_name == "Nithin Kishore R S"
        for order in orders
    )

    output = capsys.readouterr().out
    assert "Sample orders inserted/updated successfully!" in output


def test_seed_orders_updates_existing_orders(test_db):
    """Verify that existing orders are updated without duplication."""

    existing_order = Order(
        order_id="ORD1001",
        customer_name="Old Customer",
        product_name="Old Product",
        order_status="Pending",
        delivery_date="2026-01-01",
    )

    test_db.add(existing_order)
    test_db.commit()

    seed_db.seed_orders()

    orders = test_db.query(Order).all()
    updated_order = (
        test_db.query(Order)
        .filter(Order.order_id == "ORD1001")
        .first()
    )

    assert len(orders) == 3
    assert updated_order.customer_name == "Nithin Kishore R S"
    assert updated_order.product_name == "Laptop"
    assert updated_order.order_status == "Shipped"
    assert updated_order.delivery_date == "2026-11-22"


def test_seed_orders_missing_customer(monkeypatch, capsys):
    """Verify graceful handling when the customer does not exist."""

    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )

    Base.metadata.create_all(bind=engine)

    TestingSession = sessionmaker(bind=engine)
    db = TestingSession()

    monkeypatch.setattr(seed_db, "SessionLocal", lambda: db)

    try:
        seed_db.seed_orders()

        output = capsys.readouterr().out

        assert "Customer account not found" in output
        assert db.query(Order).count() == 0

    finally:
        db.close()
        engine.dispose()


def test_seed_orders_rolls_back_on_commit_error(
    test_db, monkeypatch, capsys
):
    """Verify rollback when the database commit fails."""

    def failing_commit():
        raise RuntimeError("Simulated database error")

    monkeypatch.setattr(test_db, "commit", failing_commit)

    seed_db.seed_orders()

    output = capsys.readouterr().out

    assert "Error inserting orders" in output
    assert "Simulated database error" in output

    # Verify that the failed transaction did not persist orders.
    assert test_db.query(Order).count() == 0
