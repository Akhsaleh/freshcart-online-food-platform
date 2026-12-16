"""Domain models for Shopping Carts, Orders, Payments, Invoices, Refunds, Delivery, and Support."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import List, Optional


@dataclass
class CartItem:
    cart_item_id: Optional[int]
    cart_id: int
    product_id: int
    quantity: int
    unit_price: float = 0.0
    product_name: str = ""

    def get_line_total(self) -> float:
        return round(self.unit_price * self.quantity, 2)


@dataclass
class ShoppingCart:
    cart_id: Optional[int]
    user_id: int
    items: List[CartItem] = field(default_factory=list)

    def calculate_subtotal(self) -> float:
        return round(sum(item.get_line_total() for item in self.items), 2)


@dataclass
class DeliveryTimeSlot:
    slot_id: Optional[int]
    slot_date: str
    start_time: str
    end_time: str
    max_orders: int = 20
    current_orders: int = 0
    is_active: bool = True

    def is_available(self) -> bool:
        return self.is_active and self.current_orders < self.max_orders


@dataclass
class Promotion:
    promo_id: Optional[int]
    code: str
    discount_type: str
    discount_value: float
    min_order_amount: float = 0.0
    max_discount_amount: Optional[float] = None
    start_date: str = ""
    end_date: str = ""
    usage_limit: int = 100
    times_used: int = 0
    is_active: bool = True


@dataclass
class OrderItem:
    order_item_id: Optional[int]
    order_id: int
    product_id: int
    product_name_snapshot: str
    unit_price: float
    quantity: int
    line_total: float


@dataclass
class Order:
    order_id: Optional[int]
    order_number: str
    customer_id: int
    vendor_id: int
    address_id: int
    slot_id: int
    status: str
    subtotal: float
    tax_amount: float
    delivery_fee: float
    discount_amount: float
    total_amount: float
    payment_method: str
    payment_status: str
    promo_id: Optional[int] = None
    cancellation_reason: Optional[str] = None
    placed_at: Optional[str] = None

    def can_cancel(self) -> bool:
        return self.status in ("Confirmed", "Preparing", "ReadyForPickup")


@dataclass
class Payment:
    payment_id: Optional[int]
    order_id: int
    method: str
    amount: float
    status: str
    gateway_name: Optional[str] = None
    gateway_transaction_id: Optional[str] = None
    gateway_response_code: Optional[str] = None


@dataclass
class Invoice:
    invoice_id: Optional[int]
    order_id: int
    invoice_number: str
    subtotal: float
    tax_amount: float
    delivery_fee: float
    total_amount: float
    pdf_url: Optional[str] = None


@dataclass
class Refund:
    refund_id: Optional[int]
    payment_id: int
    order_id: int
    amount: float
    reason: str
    status: str
    gateway_refund_id: Optional[str] = None


@dataclass
class Delivery:
    delivery_id: Optional[int]
    order_id: int
    delivery_agent_id: int
    status: str
    current_latitude: Optional[float] = None
    current_longitude: Optional[float] = None
    estimated_arrival_time: Optional[str] = None


@dataclass
class SupportTicket:
    ticket_id: Optional[int]
    ticket_number: str
    user_id: int
    ticket_type: str
    issue_category: str
    subject: str
    description: str
    status: str = "Open"
    priority: str = "Medium"
    order_id: Optional[int] = None


@dataclass
class TicketResponse:
    response_id: Optional[int]
    ticket_id: int
    responder_id: int
    response_text: str
    is_internal_note: bool = False


@dataclass
class Notification:
    notification_id: Optional[int]
    user_id: int
    channel: str
    notification_type: str
    title: str
    message: str
    is_read: bool = False


@dataclass
class AuditLog:
    log_id: Optional[int]
    user_id: Optional[int]
    action: str
    entity_name: str
    entity_id: Optional[int]
    details: str = ""
