# This module contains the OrderTracker class, which encapsulates the core
# business logic for managing orders.

from enum import Enum

class OrderStatus(str, Enum):
    PENDING = "pending"
    PROCESSING = "processing"
    SHIPPED = "shipped"

# Valid statuses that an order can have.
VALID_STATUSES = {status.value for status in OrderStatus}


class OrderTracker:
    """
    Manages customer orders, providing functionalities to add, update,
    and retrieve order information.
    """
    def __init__(self, storage):
        required_methods = ['save_order', 'get_order', 'get_all_orders']
        for method in required_methods:
            if not hasattr(storage, method) or not callable(getattr(storage, method)):
                raise TypeError(f"Storage object must implement a callable '{method}' method.")
        self.storage = storage

    def add_order(self, order_id: str, item_name: str, quantity: int,
                  customer_id: str, status: str = OrderStatus.PENDING):
        """
        Adds a new order to the tracker.
        Validates all inputs and prevents duplicate order IDs.
        Returns the created order dict.
        """
        # Validate required string fields
        if not order_id or not isinstance(order_id, str) or not order_id.strip():
            raise ValueError("order_id is required and must be a non-empty string.")
        if not item_name or not isinstance(item_name, str) or not item_name.strip():
            raise ValueError("item_name is required and must be a non-empty string.")
        if not customer_id or not isinstance(customer_id, str) or not customer_id.strip():
            raise ValueError("customer_id is required and must be a non-empty string.")

        # Validate quantity
        if not isinstance(quantity, int) or isinstance(quantity, bool) or quantity < 1:
            raise ValueError("quantity must be a positive integer (>= 1).")

        # Validate status
        if status not in VALID_STATUSES:
            raise ValueError(
                f"Invalid status '{status}'. Must be one of: {', '.join(sorted(VALID_STATUSES))}."
            )

        # Check for duplicate order ID
        existing = self.storage.get_order(order_id)
        if existing:
            raise ValueError(f"An order with ID '{order_id}' already exists.")

        order_data = {
            "order_id": order_id,
            "item_name": item_name,
            "quantity": quantity,
            "customer_id": customer_id,
            "status": status,
        }
        self.storage.save_order(order_id, order_data)
        return order_data

    def get_order_by_id(self, order_id: str):
        """
        Retrieves an order by its ID.
        Raises ValueError if order_id is empty or order is not found.
        """
        if not order_id or not isinstance(order_id, str) or not order_id.strip():
            raise ValueError("order_id is required and must be a non-empty string.")

        order = self.storage.get_order(order_id)
        if not order:
            raise ValueError(f"Order with ID '{order_id}' not found.")
        return order

    def update_order_status(self, order_id: str, new_status: str):
        """
        Updates the status of an existing order.
        Raises ValueError for invalid order_id, non-existent order, or invalid status.
        Returns the updated order dict.
        """
        if not order_id or not isinstance(order_id, str) or not order_id.strip():
            raise ValueError("order_id is required and must be a non-empty string.")

        if new_status not in VALID_STATUSES:
            raise ValueError(
                f"Invalid status '{new_status}'. Must be one of: {', '.join(sorted(VALID_STATUSES))}."
            )

        order = self.storage.get_order(order_id)
        if not order:
            raise ValueError(f"Order with ID '{order_id}' not found.")

        order["status"] = new_status
        self.storage.save_order(order_id, order)
        return order

    def list_all_orders(self):
        """Returns a list of all orders."""
        all_orders = self.storage.get_all_orders()
        return list(all_orders.values())

    def list_orders_by_status(self, status: str):
        """Returns a list of orders filtered by the given status."""
        return [
            order for order in self.list_all_orders()
            if order.get("status") == status
        ]

    def list_orders_by_customer(self, customer_id: str, status: str = None):
        """
        Returns a list of orders for a given customer.
        Optionally filters by status when provided.
        """
        orders = [
            order for order in self.list_all_orders()
            if order.get("customer_id") == customer_id
        ]
        if status:
            orders = [o for o in orders if o.get("status") == status]
        return orders

    def delete_order(self, order_id: str):
        """
        Deletes an order by its ID.
        Raises ValueError if order_id is empty or order is not found.
        Returns the deleted order dict.
        """
        if not order_id or not isinstance(order_id, str) or not order_id.strip():
            raise ValueError("order_id is required and must be a non-empty string.")

        order = self.storage.get_order(order_id)
        if not order:
            raise ValueError(f"Order with ID '{order_id}' not found.")

        self.storage.delete_order(order_id)
        return order
