"""
CORRECT — Range
===============
Does the value fall within a reasonable minimum and maximum?
Test the boundaries: exactly at the limit, just inside, and just outside.

Ask yourself: "What is the smallest/largest valid value? What happens one step beyond?"
Common techniques: boundary-value analysis, parametrize for multiple boundary combos.
"""
import pytest
from models import Product
from order_service import MAX_DISCOUNT, MAX_QUANTITY, MIN_DISCOUNT, MIN_QUANTITY, add_item, apply_discount, set_product_price
from models import Order, OrderItem, Customer
from datetime import datetime


@pytest.fixture
def blank_order():
    customer = Customer("CUST-ZZ9999", "Test User", "test@example.com")
    return Order("ORD-20260513-ZZ01", customer, created_at=datetime.utcnow())


@pytest.fixture
def stocked_product():
    return Product("TMP-00001", "Temp", price=10.00, stock=100)


class TestDiscountRange:
    """Discount percent must be between 0.0 and 100.0 inclusive."""

    def test_zero_percent_discount_is_accepted(self, stocked_product):
        # Lower boundary: exactly 0% — no discount, price unchanged
        result = apply_discount(stocked_product.price, MIN_DISCOUNT)
        assert result == stocked_product.price

    def test_hundred_percent_discount_is_accepted(self, stocked_product):
        # Upper boundary: exactly 100% — item is free
        result = apply_discount(stocked_product.price, MAX_DISCOUNT)
        assert result == 0.0

    def test_typical_discount_within_range_is_accepted(self, stocked_product):
        result = apply_discount(100.00, 20.0)
        assert result == 80.0

    def test_discount_just_below_minimum_is_rejected(self, stocked_product):
        # Just outside lower boundary: -0.01%
        with pytest.raises(ValueError):
            apply_discount(stocked_product.price, -0.01)

    def test_discount_just_above_maximum_is_rejected(self, stocked_product):
        # Just outside upper boundary: 100.01%
        with pytest.raises(ValueError):
            apply_discount(stocked_product.price, 100.01)


class TestQuantityRange:
    """Item quantity must be between 1 and 100 inclusive."""

    def test_quantity_at_minimum_is_accepted(self, blank_order, stocked_product):
        # Lower boundary: exactly 1
        add_item(blank_order, OrderItem(product=stocked_product, quantity=MIN_QUANTITY))
        assert len(blank_order.items) == 1

    def test_quantity_at_maximum_is_accepted(self, blank_order, stocked_product):
        # Upper boundary: exactly 100
        add_item(blank_order, OrderItem(product=stocked_product, quantity=MAX_QUANTITY))
        assert len(blank_order.items) == 1

    def test_quantity_below_minimum_is_rejected(self, blank_order, stocked_product):
        # Just outside lower boundary: 0
        with pytest.raises(ValueError):
            add_item(blank_order, OrderItem(product=stocked_product, quantity=0))

    def test_quantity_above_maximum_is_rejected(self, blank_order, stocked_product):
        # Just outside upper boundary: 101
        with pytest.raises(ValueError):
            add_item(blank_order, OrderItem(product=stocked_product, quantity=101))


class TestPriceRange:
    """Product price must be between MIN_PRICE (0.01) and MAX_PRICE (99,999.99)."""

    def test_price_at_minimum_is_accepted(self, stocked_product):
        set_product_price(stocked_product, 0.01)
        assert stocked_product.price == 0.01

    def test_price_at_maximum_is_accepted(self, stocked_product):
        set_product_price(stocked_product, 99_999.99)
        assert stocked_product.price == 99_999.99

    def test_price_of_zero_is_rejected(self, stocked_product):
        with pytest.raises(ValueError):
            set_product_price(stocked_product, 0.00)

    def test_negative_price_is_rejected(self, stocked_product):
        with pytest.raises(ValueError):
            set_product_price(stocked_product, -1.00)
