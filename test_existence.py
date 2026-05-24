"""
CORRECT — Existence
===================
Does the value exist at all? Is it non-null, non-empty, non-zero?
Things that "should be there" may sometimes not be — your code must handle that.

Ask yourself: "What if this thing doesn't exist? What should blow up, and what should degrade gracefully?"
Common techniques: None checks, empty-collection guards, missing-field detection.
"""
import pytest
from models import Customer, Order, OrderItem, Product
from order_service import (
    add_item,
    calculate_total,
    ensure_product_in_stock,
    validate_customer,
)
from datetime import datetime


@pytest.fixture
def empty_order(valid_customer):
    return Order("ORD-20260513-EX01", valid_customer, created_at=datetime.utcnow())


class TestProductExistence:
    """A None product or an out-of-stock product must be caught before adding to an order."""

    def test_adding_none_product_raises(self, empty_order):
        item = OrderItem(product=None, quantity=1)
        with pytest.raises(ValueError, match="None"):
            add_item(empty_order, item)

    def test_adding_out_of_stock_product_raises(self, empty_order):
        out_of_stock = Product("OOS-00001", "Gone", price=5.00, stock=0)
        item = OrderItem(product=out_of_stock, quantity=1)
        with pytest.raises(ValueError, match="out of stock"):
            add_item(empty_order, item)

    def test_product_with_stock_passes_existence_check(self):
        p = Product("ABC-12345", "Available", price=5.00, stock=1)
        ensure_product_in_stock(p)  # Should not raise

    def test_none_product_fails_existence_check(self):
        with pytest.raises(ValueError):
            ensure_product_in_stock(None)


class TestOrderItemsExistence:
    """An order with no items cannot have a total calculated."""

    def test_calculate_total_on_empty_order_raises(self, empty_order):
        with pytest.raises(ValueError, match="no items"):
            calculate_total(empty_order)

    def test_calculate_total_on_order_with_items_succeeds(self, order_with_one_item):
        total = calculate_total(order_with_one_item)
        assert total > 0


class TestCustomerExistence:
    """A customer must have a non-empty name and a valid email."""

    def test_customer_with_empty_name_is_rejected(self):
        c = Customer("CUST-AB1234", name="", email="a@b.com")
        with pytest.raises(ValueError, match="name"):
            validate_customer(c)

    def test_customer_with_whitespace_only_name_is_rejected(self):
        c = Customer("CUST-AB1234", name="   ", email="a@b.com")
        with pytest.raises(ValueError, match="name"):
            validate_customer(c)

    def test_customer_with_invalid_email_is_rejected(self):
        c = Customer("CUST-AB1234", name="Jane", email="not-an-email")
        with pytest.raises(ValueError, match="email"):
            validate_customer(c)

    def test_valid_customer_passes_validation(self, valid_customer):
        validate_customer(valid_customer)  # Should not raise
