"""Module 5: Order Tracking, History, Reorder, Cancellation & Refunds (FR-23..28, FR-31)."""

from __future__ import annotations

from datetime import datetime
from typing import Any, Dict, List, Optional, Tuple

from app.patterns.factory import PaymentProcessorFactory
from app.patterns.observer import EventManager
from app.patterns.singleton import DatabaseManager
from app.services.cart_service import CartService


class OrderService:
    """Manages customer order history, tracking, invoices, 1-click reorder, and cancellations/refunds."""

    def __init__(self, db: DatabaseManager, events: EventManager, cart_service: CartService) -> None:
        self.db = db
        self.events = events
        self.cart_service = cart_service

    def list_customer_orders(self, customer_id: int) -> List[Dict[str, Any]]:
        conn = self.db.get_connection()
        try:
            rows = conn.execute(
                """
                SELECT o.*, v.store_name AS vendor_name, i.invoice_number,
                       d.status AS delivery_status, d.estimated_arrival_time
                FROM orders o
                JOIN vendors v ON o.vendor_id = v.vendor_id
                LEFT JOIN invoices i ON o.order_id = i.order_id
                LEFT JOIN deliveries d ON o.order_id = d.order_id
                WHERE o.customer_id = ?
                ORDER BY o.order_id DESC
                """,
                (customer_id,),
            ).fetchall()
            return [dict(r) for r in rows]
        finally:
            conn.close()

    def get_order_detail(self, order_id: int, user_id: int, role: str) -> Optional[Dict[str, Any]]:
        conn = self.db.get_connection()
        try:
            row = conn.execute(
                """
                SELECT o.*, v.store_name AS vendor_name, c.full_name AS customer_name, c.phone AS customer_phone,
                       a.label AS address_label, a.street, a.building_no, a.city, a.latitude AS dest_lat, a.longitude AS dest_lng,
                       s.slot_date, s.start_time, s.end_time,
                       p.gateway_name, p.gateway_transaction_id, p.gateway_response_code, p.status AS tx_status,
                       i.invoice_id, i.invoice_number, i.issued_at
                FROM orders o
                JOIN vendors v ON o.vendor_id = v.vendor_id
                JOIN users c ON o.customer_id = c.user_id
                JOIN addresses a ON o.address_id = a.address_id
                JOIN delivery_time_slots s ON o.slot_id = s.slot_id
                LEFT JOIN payments p ON o.order_id = p.order_id
                LEFT JOIN invoices i ON o.order_id = i.order_id
                WHERE o.order_id = ?
                """,
                (order_id,),
            ).fetchone()
            if not row:
                return None
            order = dict(row)
            if role == "Customer" and order["customer_id"] != user_id:
                return None
            if role == "Vendor" and order["vendor_id"] != user_id:
                return None

            order["items"] = [
                dict(r)
                for r in conn.execute(
                    "SELECT oi.*, pr.primary_image_url FROM order_items oi JOIN products pr ON oi.product_id = pr.product_id WHERE oi.order_id = ?",
                    (order_id,),
                ).fetchall()
            ]
            delivery = conn.execute(
                """
                SELECT d.*, u.full_name AS agent_name, u.phone AS agent_phone, da.vehicle_type, da.license_plate
                FROM deliveries d
                JOIN delivery_agents da ON d.delivery_agent_id = da.agent_id
                JOIN users u ON da.agent_id = u.user_id
                WHERE d.order_id = ?
                """,
                (order_id,),
            ).fetchone()
            order["delivery"] = dict(delivery) if delivery else None
            refund = conn.execute("SELECT * FROM refunds WHERE order_id = ? ORDER BY refund_id DESC LIMIT 1", (order_id,)).fetchone()
            order["refund"] = dict(refund) if refund else None
            return order
        finally:
            conn.close()

    def cancel_order(self, order_id: int, customer_id: int, reason: str) -> Tuple[bool, str]:
        reason_clean = reason.strip() or "Customer requested cancellation prior to dispatch."
        with self.db.transaction() as conn:
            order = conn.execute("SELECT * FROM orders WHERE order_id = ? AND customer_id = ?", (order_id, customer_id)).fetchone()
            if not order:
                return False, "Order not found."
            if order["status"] in ("OutForDelivery", "Delivered"):
                return False, "Order has already been dispatched and cannot be cancelled automatically. Please submit a support ticket."
            if order["status"] in ("Cancelled", "Rejected"):
                return False, f"Order is already {order['status']}."

            # Restore stock
            items = conn.execute("SELECT product_id, quantity FROM order_items WHERE order_id = ?", (order_id,)).fetchall()
            for item in items:
                conn.execute(
                    "UPDATE products SET stock_quantity = stock_quantity + ?, is_out_of_stock = 0 WHERE product_id = ?",
                    (item["quantity"], item["product_id"]),
                )

            new_payment_status = order["payment_status"]
            refund_msg = "No online refund required (Cash on Delivery)."
            if order["payment_status"] == "Paid":
                pay = conn.execute("SELECT * FROM payments WHERE order_id = ?", (order_id,)).fetchone()
                strategy = PaymentProcessorFactory.create(order["payment_method"])
                ref_res = strategy.refund(pay["gateway_transaction_id"] or "", float(order["total_amount"]))
                if ref_res.success:
                    new_payment_status = "Refunded"
                    conn.execute("UPDATE payments SET status = 'Refunded' WHERE payment_id = ?", (pay["payment_id"],))
                    conn.execute(
                        """
                        INSERT INTO refunds (payment_id, order_id, amount, reason, status, gateway_refund_id, processed_by, completed_at)
                        VALUES (?, ?, ?, ?, 'Completed', ?, ?, CURRENT_TIMESTAMP)
                        """,
                        (pay["payment_id"], order_id, order["total_amount"], reason_clean, ref_res.gateway_refund_id, customer_id),
                    )
                    refund_msg = ref_res.message

            conn.execute(
                """
                UPDATE orders
                SET status = 'Cancelled', payment_status = ?, cancellation_reason = ?, cancelled_at = ?
                WHERE order_id = ?
                """,
                (new_payment_status, reason_clean, datetime.now().isoformat(), order_id),
            )

        self.events.notify(
            "REFUND_PROCESSED" if new_payment_status == "Refunded" else "ORDER_STATUS_CHANGED",
            {
                "user_id": customer_id,
                "actor_id": customer_id,
                "channel": "Email",
                "title": f"Order Cancelled: {order['order_number']}",
                "message": f"Order {order['order_number']} was cancelled. {refund_msg}",
                "entity_name": "orders",
                "entity_id": order_id,
            },
        )
        return True, f"Order {order['order_number']} cancelled. {refund_msg}"

    def reorder(self, order_id: int, customer_id: int) -> Tuple[bool, str]:
        conn = self.db.get_connection()
        try:
            order = conn.execute("SELECT order_id FROM orders WHERE order_id = ? AND customer_id = ?", (order_id, customer_id)).fetchone()
            if not order:
                return False, "Order not found."
            items = conn.execute("SELECT product_id, quantity FROM order_items WHERE order_id = ?", (order_id,)).fetchall()
        finally:
            conn.close()

        added = 0
        skipped = []
        for item in items:
            ok, msg = self.cart_service.add_item(customer_id, item["product_id"], item["quantity"])
            if ok:
                added += 1
            else:
                skipped.append(msg)
        if added == 0:
            return False, "None of the items from this order are currently in stock."
        if skipped:
            return True, f"Added {added} item(s) to cart. Some items were skipped: {'; '.join(skipped)}"
        return True, f"Added all {added} item(s) from previous order into your shopping cart."
