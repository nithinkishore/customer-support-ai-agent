"""Database-backed tests for customer-scoped order lookup."""
import uuid
import pytest

from app.database.connection import SessionLocal
from app.database.models import Customer, Order
from app.agent.tools import check_order_status


@pytest.fixture
def customers_and_orders():
    db = SessionLocal()
    suffix = uuid.uuid4().hex
    customer_a = Customer(
        full_name="Pytest Order Customer A",
        email=f"pytest-order-a-{suffix}@example.test",
        password_hash="test-only-not-a-login-credential",
    )
    customer_b = Customer(
        full_name="Pytest Order Customer B",
        email=f"pytest-order-b-{suffix}@example.test",
        password_hash="test-only-not-a-login-credential",
    )
    db.add_all([customer_a, customer_b])
    db.commit()
    db.refresh(customer_a)
    db.refresh(customer_b)

    order_id = f"ORD-TEST-{suffix[:12].upper()}"
    db.add(Order(
        order_id=order_id,
        customer_id=customer_a.id,
        customer_name=customer_a.full_name,
        product_name="Pytest Product",
        order_status="Shipped",
        delivery_date="2026-12-15",
    ))
    db.commit()

    data = {
        "customer_a_id": customer_a.id,
        "customer_b_id": customer_b.id,
        "order_id": order_id,
    }
    db.close()
    yield data

    db = SessionLocal()
    db.query(Order).filter(Order.order_id == order_id).delete()
    db.query(Customer).filter(
        Customer.id.in_([data["customer_a_id"], data["customer_b_id"]])
    ).delete(synchronize_session=False)
    db.commit()
    db.close()


def test_customer_can_access_own_order(customers_and_orders):
    result = check_order_status(
        customers_and_orders["order_id"], customers_and_orders["customer_a_id"]
    )
    assert result["success"] is True
    assert result["order_id"] == customers_and_orders["order_id"]
    assert result["order_status"] == "Shipped"


def test_customer_cannot_access_another_customers_order(customers_and_orders):
    result = check_order_status(
        customers_and_orders["order_id"], customers_and_orders["customer_b_id"]
    )
    assert result["success"] is False
    assert "not found" in result["message"].lower()


def test_invalid_order_id_returns_not_found(customers_and_orders):
    result = check_order_status(
        "ORD-DOES-NOT-EXIST", customers_and_orders["customer_a_id"]
    )
    assert result["success"] is False
    assert "not found" in result["message"].lower()


def test_missing_customer_id_is_rejected():
    result = check_order_status("ORD-ANY", None)
    assert result == {
        "success": False, "message": "Authentication required."
    }
