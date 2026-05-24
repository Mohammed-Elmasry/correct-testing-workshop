"""
CORRECT — Order
===============
Is a set of values ordered correctly? Does a sequence of operations
happen in the right order?

Ask yourself: "Does the system preserve or enforce ordering?"
Common techniques: sorted-list assertions, state machine checks, lifecycle ordering.
"""
import pytest
from datetime import datetime, timedelta
from models import Customer, Order, OrderItem, Product
from order_service import (
    add_item,
    get_items_by_price,
    get_order_history,
    mark_delivered,
    mark_paid,
    mark_shipped,
)


class TestSortedOutput:
    """Functions that return collections must return them in the documented order."""

    def test_order_history_is_sorted_chronologically(self, valid_customer, valid_product):
        # Create three orders with out-of-order timestamps
        base = datetime(2026, 1, 1)
        o1 = Order("ORD-20260101-AA01", valid_customer, created_at=base + timedelta(days=2))
        o2 = Order("ORD-20260101-AA02", valid_customer, created_at=base + timedelta(days=0))
        o3 = Order("ORD-20260101-AA03", valid_customer, created_at=base + timedelta(days=1))

        result = get_order_history([o1, o2, o3])

        assert [o.order_id for o in result] == [o2.order_id, o3.order_id, o1.order_id]

    def test_items_are_sorted_by_price_ascending(self, pending_order):
        cheap = Product("AAA-00001", "Cheap", price=1.00, stock=5)
        mid = Product("BBB-00002", "Mid", price=5.00, stock=5)
        expensive = Product("CCC-00003", "Expensive", price=20.00, stock=5)

        pending_order.items = [
            OrderItem(product=expensive, quantity=1),
            OrderItem(product=cheap, quantity=1),
            OrderItem(product=mid, quantity=1),
        ]

        result = get_items_by_price(pending_order)

        prices = [item.product.price for item in result]
        assert prices == sorted(prices)

    def test_order_history_with_single_order_returns_that_order(self, valid_customer):
        o = Order("ORD-20260101-AA01", valid_customer, created_at=datetime(2026, 1, 1))
        result = get_order_history([o])
        assert result == [o]

    def test_empty_order_history_returns_empty_list(self):
        assert get_order_history([]) == []


class TestLifecycleOrder:
    """The order status lifecycle must follow: pending → paid → shipped → delivered."""

    def test_cannot_ship_before_paying(self, order_with_one_item):
        with pytest.raises(ValueError, match="paid"):
            mark_shipped(order_with_one_item)

    def test_cannot_deliver_before_shipping(self, order_with_one_item):
        mark_paid(order_with_one_item)
        with pytest.raises(ValueError, match="shipped"):
            mark_delivered(order_with_one_item)

    def test_full_lifecycle_succeeds_in_correct_order(self, order_with_one_item):
        mark_paid(order_with_one_item)
        mark_shipped(order_with_one_item)
        mark_delivered(order_with_one_item)
        assert order_with_one_item.status == "delivered"
