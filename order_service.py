import re
from datetime import datetime

from models import Customer, Order, OrderItem, Product

MAX_ITEMS_PER_ORDER = 10
MIN_QUANTITY = 1
MAX_QUANTITY = 100
MIN_PRICE = 0.01
MAX_PRICE = 99_999.99
MIN_DISCOUNT = 0.0
MAX_DISCOUNT = 100.0

SKU_PATTERN = re.compile(r"^[A-Z]{3}-\d{5}$")
CUSTOMER_ID_PATTERN = re.compile(r"^CUST-[A-Z0-9]{6}$")
EMAIL_PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
ORDER_ID_PATTERN = re.compile(r"^ORD-\d{8}-[A-Z0-9]{4}$")


def validate_sku(sku: str) -> bool:
    """SKU must be exactly: 3 uppercase letters, dash, 5 digits. e.g. ABC-12345"""
    return bool(SKU_PATTERN.match(sku))


def validate_customer_id(customer_id: str) -> bool:
    """Customer ID must be: CUST- followed by exactly 6 uppercase alphanumerics."""
    return bool(CUSTOMER_ID_PATTERN.match(customer_id))


def validate_email(email: str) -> bool:
    """Email must contain exactly one @, with non-empty local and domain parts."""
    return bool(EMAIL_PATTERN.match(email))


def validate_order_id(order_id: str) -> bool:
    """Order ID must be: ORD-YYYYMMDD-XXXX (8 digits, 4 alphanumerics)."""
    return bool(ORDER_ID_PATTERN.match(order_id))


def validate_customer(customer: Customer) -> None:
    """Customer must have a non-empty name and a valid email."""
    if not customer or not customer.name or not customer.name.strip():
        raise ValueError("Customer name cannot be empty")
    if not validate_email(customer.email):
        raise ValueError(f"Customer has invalid email: '{customer.email}'")


def ensure_product_in_stock(product: Product) -> None:
    """Product must exist and have stock available."""
    if product is None:
        raise ValueError("Product cannot be None")
    if product.stock <= 0:
        raise ValueError(f"Product '{product.sku}' is out of stock")


def apply_discount(price: float, discount_percent: float) -> float:
    """Apply a discount to a price. Discount must be between 0% and 100%."""
    if discount_percent < MIN_DISCOUNT or discount_percent > MAX_DISCOUNT:
        raise ValueError(
            f"Discount must be between {MIN_DISCOUNT} and {MAX_DISCOUNT}, got {discount_percent}"
        )
    return round(price * (1 - discount_percent / 100), 2)


def set_product_price(product: Product, price: float) -> None:
    """Price must be between MIN_PRICE and MAX_PRICE."""
    if price < MIN_PRICE or price > MAX_PRICE:
        raise ValueError(f"Price must be between {MIN_PRICE} and {MAX_PRICE}, got {price}")
    product.price = price


def add_item(order: Order, item: OrderItem) -> None:
    """
    Add an item to an order.
    - Order cannot exceed MAX_ITEMS_PER_ORDER distinct line items.
    - Item quantity must be between MIN_QUANTITY and MAX_QUANTITY.
    - Product must be in stock.
    """
    ensure_product_in_stock(item.product)
    if item.quantity < MIN_QUANTITY or item.quantity > MAX_QUANTITY:
        raise ValueError(
            f"Quantity must be between {MIN_QUANTITY} and {MAX_QUANTITY}, got {item.quantity}"
        )
    if len(order.items) >= MAX_ITEMS_PER_ORDER:
        raise ValueError(f"Order cannot have more than {MAX_ITEMS_PER_ORDER} line items")
    order.items.append(item)


def calculate_total(order: Order) -> float:
    """Calculate order total. Order must have at least one item."""
    if not order.items:
        raise ValueError("Cannot calculate total: order has no items")
    return round(sum(item.product.price * item.quantity for item in order.items), 2)


def get_order_history(orders: list) -> list:
    """Return orders sorted chronologically by creation date (ascending)."""
    return sorted(orders, key=lambda o: o.created_at)


def get_items_by_price(order: Order) -> list:
    """Return order items sorted by unit price, lowest first."""
    return sorted(order.items, key=lambda i: i.product.price)


def mark_paid(order: Order) -> None:
    """Transition order from 'pending' to 'paid'. Must be pending first."""
    if order.status != "pending":
        raise ValueError(f"Only 'pending' orders can be paid. Current status: '{order.status}'")
    order.paid_at = datetime.utcnow()
    order.status = "paid"


def mark_shipped(order: Order) -> None:
    """Transition order from 'paid' to 'shipped'. Must be paid first."""
    if order.status != "paid":
        raise ValueError(f"Order must be 'paid' before shipping. Current status: '{order.status}'")
    order.shipped_at = datetime.utcnow()
    order.status = "shipped"


def mark_delivered(order: Order) -> None:
    """Transition order from 'shipped' to 'delivered'. Must be shipped first."""
    if order.status != "shipped":
        raise ValueError(
            f"Order must be 'shipped' before delivery. Current status: '{order.status}'"
        )
    order.delivered_at = datetime.utcnow()
    order.status = "delivered"
