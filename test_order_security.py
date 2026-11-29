
from app.agent.tools import check_order_status

# Customer ID 2 is the registered owner.
print("\nTEST 1: Correct customer")
result = check_order_status("ORD1001", 2)
print(result)

# Customer ID 3 is a different customer.
print("\nTEST 2: Different customer")
result = check_order_status("ORD1001", 3)
print(result)

# Test a non-existent order.
print("\nTEST 3: Invalid order")
result = check_order_status("ORD9999", 2)
print(result)
