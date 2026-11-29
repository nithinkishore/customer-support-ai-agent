
from app.database.connection import SessionLocal
from app.database.models import Customer, Order


def seed_orders():
    db = SessionLocal()

    try:
        # Find the registered customer by email.
        customer = (
            db.query(Customer)
            .filter(
                Customer.email == "nithinkishore.36@gmail.com"
            )
            .first()
        )

        if not customer:
            print("Customer account not found. Please register first.")
            return

        sample_orders = [
            {
                "order_id": "ORD1001",
                "product_name": "Laptop",
                "order_status": "Shipped",
                "delivery_date": "2026-11-22",
            },
            {
                "order_id": "ORD1002",
                "product_name": "Mobile",
                "order_status": "Processing",
                "delivery_date": "2026-11-25",
            },
            {
                "order_id": "ORD1003",
                "product_name": "Headphones",
                "order_status": "Delivered",
                "delivery_date": "2026-11-18",
            },
        ]

        for item in sample_orders:
            order = (
                db.query(Order)
                .filter(Order.order_id == item["order_id"])
                .first()
            )

            if order:
                order.customer_id = customer.id
                order.customer_name = customer.full_name
                order.product_name = item["product_name"]
                order.order_status = item["order_status"]
                order.delivery_date = item["delivery_date"]
            else:
                db.add(
                    Order(
                        order_id=item["order_id"],
                        customer_id=customer.id,
                        customer_name=customer.full_name,
                        product_name=item["product_name"],
                        order_status=item["order_status"],
                        delivery_date=item["delivery_date"],
                    )
                )

        db.commit()
        print("Sample orders inserted/updated successfully!")
        print(f"Customer: {customer.full_name}")
        print(f"Customer ID: {customer.id}")

    except Exception as e:
        db.rollback()
        print(f"Error inserting orders: {e}")

    finally:
        db.close()


if __name__ == "__main__":
    seed_orders()
