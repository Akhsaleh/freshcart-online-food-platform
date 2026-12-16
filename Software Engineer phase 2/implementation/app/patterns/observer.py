"""Observer / Publish-Subscribe Design Pattern (Behavioral - Lecture 9).

Decouples domain operations (order placement, status changes, stock alerts,
security lockouts, ticket updates) from side effects such as customer
notifications, vendor low-stock alerts, and audit logging.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any, Dict, List

from app.patterns.singleton import DatabaseManager


class EventObserver(ABC):
    """Abstract observer interface receiving domain event notifications."""

    @abstractmethod
    def update(self, event_type: str, payload: Dict[str, Any]) -> None:
        """Handle a published domain event."""


class EventManager:
    """Subject / Event Bus managing observer subscriptions and event broadcast."""

    def __init__(self) -> None:
        self._observers: Dict[str, List[EventObserver]] = {}

    def subscribe(self, event_type: str, observer: EventObserver) -> None:
        listeners = self._observers.setdefault(event_type, [])
        if observer not in listeners:
            listeners.append(observer)

    def unsubscribe(self, event_type: str, observer: EventObserver) -> None:
        listeners = self._observers.get(event_type, [])
        if observer in listeners:
            listeners.remove(observer)

    def notify(self, event_type: str, payload: Dict[str, Any]) -> None:
        for observer in list(self._observers.get(event_type, [])):
            observer.update(event_type, payload)
        for observer in list(self._observers.get("*", [])):
            observer.update(event_type, payload)


class NotificationObserver(EventObserver):
    """Persists customer, vendor, and agent notifications (FR-22, FR-26, FR-31)."""

    def update(self, event_type: str, payload: Dict[str, Any]) -> None:
        user_id = payload.get("user_id")
        if not user_id:
            return
        channel = payload.get("channel", "Push")
        title = payload.get("title", event_type.replace("_", " ").title())
        message = payload.get("message", "")
        db = DatabaseManager.get_instance()
        with db.transaction() as conn:
            conn.execute(
                """
                INSERT INTO notifications (user_id, channel, notification_type, title, message)
                VALUES (?, ?, ?, ?, ?)
                """,
                (user_id, channel, event_type, title, message),
            )


class AuditLogObserver(EventObserver):
    """Writes immutable security & operational audit records (NFR-27)."""

    def update(self, event_type: str, payload: Dict[str, Any]) -> None:
        db = DatabaseManager.get_instance()
        with db.transaction() as conn:
            conn.execute(
                """
                INSERT INTO audit_logs (user_id, action, entity_name, entity_id, ip_address, details)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (
                    payload.get("actor_id") or payload.get("user_id"),
                    event_type,
                    payload.get("entity_name", "System"),
                    payload.get("entity_id"),
                    payload.get("ip_address", "127.0.0.1"),
                    payload.get("details") or payload.get("message", ""),
                ),
            )


class InventoryAlertObserver(EventObserver):
    """Monitors stock transitions and emits Vendor Low-Stock / Out-of-Stock alerts (FR-34, FR-35)."""

    def update(self, event_type: str, payload: Dict[str, Any]) -> None:
        if event_type != "STOCK_UPDATED":
            return
        vendor_id = payload.get("vendor_id")
        product_name = payload.get("product_name", "Product")
        stock_qty = int(payload.get("stock_quantity", 0))
        threshold = int(payload.get("low_stock_threshold", 5))
        if not vendor_id:
            return
        db = DatabaseManager.get_instance()
        if stock_qty == 0:
            with db.transaction() as conn:
                conn.execute(
                    """
                    INSERT INTO notifications (user_id, channel, notification_type, title, message)
                    VALUES (?, 'Email', 'OUT_OF_STOCK_ALERT', ?, ?)
                    """,
                    (
                        vendor_id,
                        f"Out of Stock: {product_name}",
                        f"{product_name} has reached 0 units and was automatically marked Out of Stock (FR-34).",
                    ),
                )
        elif stock_qty <= threshold:
            with db.transaction() as conn:
                conn.execute(
                    """
                    INSERT INTO notifications (user_id, channel, notification_type, title, message)
                    VALUES (?, 'Email', 'LOW_STOCK_ALERT', ?, ?)
                    """,
                    (
                        vendor_id,
                        f"Low Stock Alert: {product_name}",
                        f"{product_name} stock dropped to {stock_qty} units (threshold: {threshold}). Please restock soon (FR-35).",
                    ),
                )


def build_default_event_manager() -> EventManager:
    """Create and wire the platform's default EventManager with all observers."""
    manager = EventManager()
    notif_obs = NotificationObserver()
    audit_obs = AuditLogObserver()
    stock_obs = InventoryAlertObserver()

    for evt in (
        "ORDER_PLACED",
        "ORDER_STATUS_CHANGED",
        "PAYMENT_SUCCESS",
        "PAYMENT_FAILED",
        "REFUND_PROCESSED",
        "DELIVERY_ASSIGNED",
        "DELIVERY_UPDATED",
        "TICKET_UPDATED",
        "VENDOR_NEW_ORDER",
    ):
        manager.subscribe(evt, notif_obs)

    manager.subscribe("STOCK_UPDATED", stock_obs)
    manager.subscribe("*", audit_obs)
    return manager
