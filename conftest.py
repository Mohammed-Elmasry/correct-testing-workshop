import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "../src"))

import pytest
from datetime import datetime, timedelta
from models import Customer, Order, OrderItem, Product


# ---------------------------------------------------------------------------
# Reusable domain object fixtures
# ---------------------------------------------------------------------------

@pytest.fixture
def valid_product():
    return Product(sku="ABC-12345", name="Widget", price=9.99, stock=50)


@pytest.fixture
def another_product():
    return Product(sku="XYZ-99999", name="Gadget", price=24.99, stock=10)


@pytest.fixture
def valid_customer():
    return Customer(customer_id="CUST-AB1234", name="Jane Doe", email="jane@example.com")


@pytest.fixture
def pending_order(valid_customer):
    return Order(
        order_id="ORD-20260513-AA01",
        customer=valid_customer,
        created_at=datetime(2026, 5, 13, 10, 0, 0),
    )


@pytest.fixture
def order_with_one_item(pending_order, valid_product):
    pending_order.items.append(OrderItem(product=valid_product, quantity=2))
    return pending_order
