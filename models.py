from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional


@dataclass
class Product:
    sku: str          # Expected format: ABC-12345 (3 uppercase letters, dash, 5 digits)
    name: str
    price: float
    stock: int


@dataclass
class Customer:
    customer_id: str  # Expected format: CUST-XXXXXX (6 alphanumeric chars)
    name: str
    email: str


@dataclass
class OrderItem:
    product: Product
    quantity: int


@dataclass
class Order:
    order_id: str
    customer: Customer
    items: list = field(default_factory=list)
    created_at: Optional[datetime] = None
    paid_at: Optional[datetime] = None
    shipped_at: Optional[datetime] = None
    delivered_at: Optional[datetime] = None
    status: str = "pending"  # pending → paid → shipped → delivered
