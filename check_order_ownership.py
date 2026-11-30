
from app.database.connection import SessionLocal
from app.database.models import Customer, Order

db = SessionLocal()

try:
    print("\n--- REGISTERED CUSTOMERS ---")

    customers = db.query(Customer).all()

    for customer in customers:
        print(
            f"ID: {customer.id} | "
            f"Name: {customer.full_name} | "
            f"Email: {customer.email}"
        )

    print("\n--- SEEDED ORDERS ---")

    orders = db.query(Order).all()

    for order in orders:
        print(
            f"Order: {order.order_id} | "
            f"Customer: {order.customer_name} | "
            f"Customer ID: {order.customer_id}"
        )

finally:
    db.close()
