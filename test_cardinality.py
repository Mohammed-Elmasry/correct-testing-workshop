"""
CORRECT — Cardinality
======================
Does the system have exactly the right number of items?
The "fence-post" errors live here: zero when one is needed,
one too many allowed, duplicates counted wrong.

Ask yourself: "What if there are 0? What if there's exactly 1?
What's the maximum, and what happens at max+1?"
Common techniques: empty-collection tests, boundary item counts,
duplicate-entry behavior.
"""
import pytest
from models import Customer, Order, OrderItem, Product
from order_service import MAX_ITEMS_PER_ORDER, add_item, calculate_total
from datetime import datetime


@pytest.fixture
def fresh_order():
    c = Customer("CUST-CD5678", "Test", "t@test.com")
    return Order("ORD-20260513-CD01", c, created_at=datetime.utcnow())


def make_product(n: int) -> Product:
    """Helper to create unique products for cardinality tests."""
    return Product(f"PRD-{n:05d}", f"Product {n}", price=float(n), stock=99)


class TestLineItemCardinality:
    """An order may have 1 to MAX_ITEMS_PER_ORDER (10) distinct line items."""

    def test_single_item_order_is_valid(self, fresh_order):
        add_item(fresh_order, OrderItem(product=make_product(1), quantity=1))
        assert len(fresh_order.items) == 1

    def test_order_at_maximum_item_count_is_accepted(self, fresh_order):
        for i in range(1, MAX_ITEMS_PER_ORDER + 1):  # Add exactly 10
            add_item(fresh_order, OrderItem(product=make_product(i), quantity=1))
        assert len(fresh_order.items) == MAX_ITEMS_PER_ORDER

    def test_adding_one_beyond_maximum_is_rejected(self, fresh_order):
        for i in range(1, MAX_ITEMS_PER_ORDER + 1):  # Fill to max
            add_item(fresh_order, OrderItem(product=make_product(i), quantity=1))

        with pytest.raises(ValueError, match="10"):
            add_item(fresh_order, OrderItem(product=make_product(99), quantity=1))

    def test_same_product_added_twice_creates_two_line_items(self, fresh_order):
        """The system does not merge duplicates; each add_item is a separate line."""
        p = make_product(1)
        add_item(fresh_order, OrderItem(product=p, quantity=1))
        add_item(fresh_order, OrderItem(product=p, quantity=1))
        assert len(fresh_order.items) == 2

    def test_order_total_reflects_quantity_not_just_line_count(self, fresh_order):
        """Cardinality of units within a line item must also be accounted for."""
        p = Product("QTY-00001", "Bulk", price=10.00, stock=200)
        add_item(fresh_order, OrderItem(product=p, quantity=5))
        assert calculate_total(fresh_order) == 50.00

    def test_empty_order_has_zero_items(self, fresh_order):
        assert len(fresh_order.items) == 0
