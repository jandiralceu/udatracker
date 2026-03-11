import pytest
from unittest.mock import Mock
from ..order_tracker import OrderTracker

# --- Fixtures for Unit Tests ---

@pytest.fixture
def mock_storage():
    """
    Provides a mock storage object for tests.
    This mock will be configured to simulate various storage behaviors.
    """
    mock = Mock()
    # By default, mock get_order to return None (no order found)
    mock.get_order.return_value = None
    # By default, mock get_all_orders to return an empty dict
    mock.get_all_orders.return_value = {}
    return mock

@pytest.fixture
def order_tracker(mock_storage):
    """
    Provides an OrderTracker instance initialized with the mock_storage.
    """
    return OrderTracker(mock_storage)

#
# --- Test functions below this line ---
#


# ===================== add_order Tests =====================

@pytest.mark.unit
class TestAddOrder:
    """Tests for the add_order method."""

    def test_add_order_success(self, order_tracker, mock_storage):
        """Adding a valid order stores correct data with default pending status."""
        result = order_tracker.add_order("ORD001", "Laptop", 2, "CUST001")

        assert result["order_id"] == "ORD001"
        assert result["item_name"] == "Laptop"
        assert result["quantity"] == 2
        assert result["customer_id"] == "CUST001"
        assert result["status"] == "pending"
        mock_storage.save_order.assert_called_once()

    def test_add_order_with_custom_status(self, order_tracker, mock_storage):
        """Adding an order with an explicit valid status stores it correctly."""
        result = order_tracker.add_order(
            "ORD002", "Phone", 1, "CUST002", status="shipped"
        )
        assert result["status"] == "shipped"

    def test_add_order_duplicate_id_raises(self, order_tracker, mock_storage):
        """Adding an order with an existing ID raises ValueError."""
        mock_storage.get_order.return_value = {"order_id": "ORD001"}
        with pytest.raises(ValueError, match="already exists"):
            order_tracker.add_order("ORD001", "Laptop", 1, "CUST001")

    def test_add_order_empty_order_id_raises(self, order_tracker):
        """Empty order_id raises ValueError."""
        with pytest.raises(ValueError, match="order_id"):
            order_tracker.add_order("", "Laptop", 1, "CUST001")

    def test_add_order_empty_item_name_raises(self, order_tracker):
        """Empty item_name raises ValueError."""
        with pytest.raises(ValueError, match="item_name"):
            order_tracker.add_order("ORD001", "", 1, "CUST001")

    def test_add_order_empty_customer_id_raises(self, order_tracker):
        """Empty customer_id raises ValueError."""
        with pytest.raises(ValueError, match="customer_id"):
            order_tracker.add_order("ORD001", "Laptop", 1, "")

    def test_add_order_invalid_quantity_raises(self, order_tracker):
        """Quantity less than 1 raises ValueError."""
        with pytest.raises(ValueError, match="quantity"):
            order_tracker.add_order("ORD001", "Laptop", 0, "CUST001")

    def test_add_order_invalid_status_raises(self, order_tracker):
        """Invalid status value raises ValueError."""
        with pytest.raises(ValueError, match="Invalid status"):
            order_tracker.add_order("ORD001", "Laptop", 1, "CUST001", status="cancelled")


# ===================== get_order_by_id Tests =====================

@pytest.mark.unit
class TestGetOrderById:
    """Tests for the get_order_by_id method."""

    def test_get_order_success(self, order_tracker, mock_storage):
        """Fetching an existing order returns its data."""
        mock_storage.get_order.return_value = {
            "order_id": "ORD001", "item_name": "Laptop",
            "quantity": 1, "customer_id": "CUST001", "status": "pending"
        }
        result = order_tracker.get_order_by_id("ORD001")
        assert result["order_id"] == "ORD001"
        assert result["item_name"] == "Laptop"

    def test_get_order_not_found_raises(self, order_tracker, mock_storage):
        """Fetching a non-existent order raises ValueError."""
        mock_storage.get_order.return_value = None
        with pytest.raises(ValueError, match="not found"):
            order_tracker.get_order_by_id("NONEXISTENT")

    def test_get_order_empty_id_raises(self, order_tracker):
        """Empty order_id raises ValueError."""
        with pytest.raises(ValueError, match="order_id"):
            order_tracker.get_order_by_id("")


# ===================== update_order_status Tests =====================

@pytest.mark.unit
class TestUpdateOrderStatus:
    """Tests for the update_order_status method."""

    def test_update_status_success(self, order_tracker, mock_storage):
        """Updating an existing order's status returns the updated order."""
        mock_storage.get_order.return_value = {
            "order_id": "ORD001", "item_name": "Laptop",
            "quantity": 1, "customer_id": "CUST001", "status": "pending"
        }
        result = order_tracker.update_order_status("ORD001", "shipped")
        assert result["status"] == "shipped"
        mock_storage.save_order.assert_called_once()

    def test_update_status_not_found_raises(self, order_tracker, mock_storage):
        """Updating a non-existent order raises ValueError."""
        mock_storage.get_order.return_value = None
        with pytest.raises(ValueError, match="not found"):
            order_tracker.update_order_status("NONEXISTENT", "shipped")

    def test_update_status_invalid_status_raises(self, order_tracker):
        """Updating to an invalid status raises ValueError."""
        with pytest.raises(ValueError, match="Invalid status"):
            order_tracker.update_order_status("ORD001", "cancelled")

    def test_update_status_empty_order_id_raises(self, order_tracker):
        """Empty order_id raises ValueError."""
        with pytest.raises(ValueError, match="order_id"):
            order_tracker.update_order_status("", "shipped")


# ===================== list_all_orders Tests =====================

@pytest.mark.unit
class TestListAllOrders:
    """Tests for the list_all_orders method."""

    def test_list_all_orders_empty(self, order_tracker, mock_storage):
        """Returns an empty list when no orders exist."""
        mock_storage.get_all_orders.return_value = {}
        result = order_tracker.list_all_orders()
        assert result == []

    def test_list_all_orders_with_data(self, order_tracker, mock_storage):
        """Returns all stored orders as a list."""
        mock_storage.get_all_orders.return_value = {
            "ORD001": {"order_id": "ORD001", "status": "pending"},
            "ORD002": {"order_id": "ORD002", "status": "shipped"},
        }
        result = order_tracker.list_all_orders()
        assert len(result) == 2
        order_ids = [o["order_id"] for o in result]
        assert "ORD001" in order_ids
        assert "ORD002" in order_ids


# ===================== list_orders_by_status Tests =====================

@pytest.mark.unit
class TestListOrdersByStatus:
    """Tests for the list_orders_by_status method."""

    def test_list_orders_by_status_matches(self, order_tracker, mock_storage):
        """Returns only orders with the requested status."""
        mock_storage.get_all_orders.return_value = {
            "ORD001": {"order_id": "ORD001", "status": "pending"},
            "ORD002": {"order_id": "ORD002", "status": "shipped"},
            "ORD003": {"order_id": "ORD003", "status": "pending"},
        }
        result = order_tracker.list_orders_by_status("pending")
        assert len(result) == 2
        assert all(o["status"] == "pending" for o in result)

    def test_list_orders_by_status_no_match(self, order_tracker, mock_storage):
        """Returns empty list when no orders match the status."""
        mock_storage.get_all_orders.return_value = {
            "ORD001": {"order_id": "ORD001", "status": "pending"},
        }
        result = order_tracker.list_orders_by_status("shipped")
        assert result == []


# ===================== delete_order Tests =====================

@pytest.mark.unit
class TestDeleteOrder:
    """Tests for the delete_order method."""

    def test_delete_order_success(self, order_tracker, mock_storage):
        """Deleting an existing order returns it and calls storage.delete_order."""
        mock_storage.get_order.return_value = {
            "order_id": "ORD001", "item_name": "Laptop",
            "quantity": 1, "customer_id": "CUST001", "status": "pending"
        }
        result = order_tracker.delete_order("ORD001")
        assert result["order_id"] == "ORD001"
        mock_storage.delete_order.assert_called_once_with("ORD001")

    def test_delete_order_not_found_raises(self, order_tracker, mock_storage):
        """Deleting a non-existent order raises ValueError."""
        mock_storage.get_order.return_value = None
        with pytest.raises(ValueError, match="not found"):
            order_tracker.delete_order("NONEXISTENT")

    def test_delete_order_empty_id_raises(self, order_tracker):
        """Empty order_id raises ValueError."""
        with pytest.raises(ValueError, match="order_id"):
            order_tracker.delete_order("")


# ===================== list_orders_by_customer Tests =====================

@pytest.mark.unit
class TestListOrdersByCustomer:
    """Tests for the list_orders_by_customer method."""

    def test_list_by_customer_success(self, order_tracker, mock_storage):
        """Returns only orders matching the given customer_id."""
        mock_storage.get_all_orders.return_value = {
            "ORD001": {"order_id": "ORD001", "customer_id": "C1", "status": "pending"},
            "ORD002": {"order_id": "ORD002", "customer_id": "C2", "status": "pending"},
            "ORD003": {"order_id": "ORD003", "customer_id": "C1", "status": "shipped"},
        }
        result = order_tracker.list_orders_by_customer("C1")
        assert len(result) == 2
        assert all(o["customer_id"] == "C1" for o in result)

    def test_list_by_customer_with_status_filter(self, order_tracker, mock_storage):
        """Returns orders matching both customer_id and status."""
        mock_storage.get_all_orders.return_value = {
            "ORD001": {"order_id": "ORD001", "customer_id": "C1", "status": "pending"},
            "ORD002": {"order_id": "ORD002", "customer_id": "C1", "status": "shipped"},
        }
        result = order_tracker.list_orders_by_customer("C1", status="pending")
        assert len(result) == 1
        assert result[0]["status"] == "pending"

    def test_list_by_customer_no_match(self, order_tracker, mock_storage):
        """Returns empty list when no orders match the customer."""
        mock_storage.get_all_orders.return_value = {
            "ORD001": {"order_id": "ORD001", "customer_id": "C1", "status": "pending"},
        }
        result = order_tracker.list_orders_by_customer("C999")
        assert result == []


