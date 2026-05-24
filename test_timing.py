"""
CORRECT — Timing
================
Do operations happen in the right sequence? Are timestamps set at the
right moment? Does the system reject out-of-order state transitions?

Ask yourself: "What if this is called too early? Too late? Twice?
Are the timestamps logically consistent with each other?"
Common techniques: state-machine guards, timestamp ordering assertions,
idempotency checks, freeze_time for deterministic time testing.
"""
import pytest
import time
from models import Customer, Order, OrderItem, Product
from order_service import mark_delivered, mark_paid, mark_shipped
from datetime import datetime


@pytest.fixture
def payable_order(valid_customer, valid_product):
    """A pending order with one item — ready to be paid."""
    order = Order(
        order_id="ORD-20260513-TM01",
        customer=valid_customer,
        created_at=datetime.utcnow(),
    )
    order.items.append(OrderItem(product=valid_product, quantity=1))
    return order


class TestTimestampAssignment:
    """Each lifecycle transition must stamp the correct timestamp field."""

    def test_paid_at_is_none_before_payment(self, payable_order):
        assert payable_order.paid_at is None

    def test_paid_at_is_set_after_mark_paid(self, payable_order):
        mark_paid(payable_order)
        assert payable_order.paid_at is not None

    def test_shipped_at_is_set_after_mark_shipped(self, payable_order):
        mark_paid(payable_order)
        mark_shipped(payable_order)
        assert payable_order.shipped_at is not None

    def test_delivered_at_is_set_after_mark_delivered(self, payable_order):
        mark_paid(payable_order)
        mark_shipped(payable_order)
        mark_delivered(payable_order)
        assert payable_order.delivered_at is not None


class TestTimestampOrdering:
    """Timestamps must be logically consistent: paid ≤ shipped ≤ delivered."""

    def test_shipped_at_is_after_paid_at(self, payable_order):
        mark_paid(payable_order)
        time.sleep(0.01)  # ensure measurable time difference
        mark_shipped(payable_order)
        assert payable_order.shipped_at >= payable_order.paid_at

    def test_delivered_at_is_after_shipped_at(self, payable_order):
        mark_paid(payable_order)
        mark_shipped(payable_order)
        time.sleep(0.01)
        mark_delivered(payable_order)
        assert payable_order.delivered_at >= payable_order.shipped_at


class TestIllegalTransitions:
    """State transitions that violate the lifecycle must raise, not silently proceed."""

    def test_cannot_pay_order_twice(self, payable_order):
        mark_paid(payable_order)
        with pytest.raises(ValueError, match="pending"):
            mark_paid(payable_order)  # Already paid — should blow up

    def test_cannot_ship_a_pending_order(self, payable_order):
        with pytest.raises(ValueError, match="paid"):
            mark_shipped(payable_order)

    def test_cannot_deliver_a_pending_order(self, payable_order):
        with pytest.raises(ValueError):
            mark_delivered(payable_order)

    def test_cannot_deliver_a_paid_but_not_shipped_order(self, payable_order):
        mark_paid(payable_order)
        with pytest.raises(ValueError, match="shipped"):
            mark_delivered(payable_order)
