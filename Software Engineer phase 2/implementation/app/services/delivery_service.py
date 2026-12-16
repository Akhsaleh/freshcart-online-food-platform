"""Module 7: Delivery Agent Assignment, GPS Tracking & Status Service (FR-29..31)."""

from __future__ import annotations

from datetime import datetime, timedelta
from typing import Any, Dict, List, Tuple

from app.patterns.observer import EventManager
from app.patterns.singleton import DatabaseManager


class DeliveryService:
    """Handles courier dashboard, availability, GPS telemetry, and delivery state transitions."""

    def __init__(self, db: DatabaseManager, events: EventManager) -> None:
        self.db = db
        self.events = events

    def get_agent_dashboard(self, agent_id: int) -> Dict[str, Any]:
        conn = self.db.get_connection()
        try:
            agent = conn.execute(
                """
                SELECT da.*, u.full_name, u.phone, u.email
                FROM delivery_agents da
                JOIN users u ON da.agent_id = u.user_id
                WHERE da.agent_id = ?
                """,
                (agent_id,),
            ).fetchone()
            deliveries = [
                dict(r)
                for r in conn.execute(
                    """
                    SELECT d.*, o.order_number, o.total_amount, o.payment_method, o.payment_status,
                           o.status AS order_status,
                           cu.full_name AS customer_name, cu.phone AS customer_phone,
                           a.street, a.building_no, a.city, a.latitude AS dest_lat, a.longitude AS dest_lng,
                           v.store_name AS vendor_name
                    FROM deliveries d
                    JOIN orders o ON d.order_id = o.order_id
                    JOIN users cu ON o.customer_id = cu.user_id
                    JOIN addresses a ON o.address_id = a.address_id
                    JOIN vendors v ON o.vendor_id = v.vendor_id
                    WHERE d.delivery_agent_id = ?
                    ORDER BY d.delivery_id DESC
                    """,
                    (agent_id,),
                ).fetchall()
            ]
            return {"agent": dict(agent) if agent else {}, "deliveries": deliveries}
        finally:
            conn.close()

    def toggle_availability(self, agent_id: int) -> bool:
        with self.db.transaction() as conn:
            row = conn.execute("SELECT is_available FROM delivery_agents WHERE agent_id = ?", (agent_id,)).fetchone()
            new_val = 0 if (row and row["is_available"]) else 1
            conn.execute("UPDATE delivery_agents SET is_available = ? WHERE agent_id = ?", (new_val, agent_id))
            return bool(new_val)

    def update_delivery_status(
        self,
        agent_id: int,
        delivery_id: int,
        new_status: str,
        latitude: float | None = None,
        longitude: float | None = None,
        notes: str = "",
    ) -> Tuple[bool, str]:
        if new_status not in ("PickedUp", "OutForDelivery", "Delivered", "Failed"):
            return False, "Invalid delivery status."

        with self.db.transaction() as conn:
            d_row = conn.execute(
                """
                SELECT d.*, o.order_number, o.customer_id, o.payment_method, o.payment_status
                FROM deliveries d
                JOIN orders o ON d.order_id = o.order_id
                WHERE d.delivery_id = ? AND d.delivery_agent_id = ?
                """,
                (delivery_id, agent_id),
            ).fetchone()
            if not d_row:
                return False, "Delivery assignment not found."

            now_iso = datetime.now().isoformat()
            eta_str = (datetime.now() + timedelta(minutes=15)).strftime("%Y-%m-%d %H:%M")

            if new_status == "PickedUp":
                conn.execute(
                    "UPDATE deliveries SET status = 'PickedUp', picked_up_at = ?, delivery_notes = COALESCE(?, delivery_notes) WHERE delivery_id = ?",
                    (now_iso, notes.strip() or None, delivery_id),
                )
            elif new_status == "OutForDelivery":
                lat = latitude if latitude is not None else (d_row["current_latitude"] or 30.0444)
                lng = longitude if longitude is not None else (d_row["current_longitude"] or 31.2357)
                conn.execute(
                    """
                    UPDATE deliveries
                    SET status = 'OutForDelivery', current_latitude = ?, current_longitude = ?,
                        estimated_arrival_time = ?, delivery_notes = COALESCE(?, delivery_notes)
                    WHERE delivery_id = ?
                    """,
                    (lat, lng, eta_str, notes.strip() or None, delivery_id),
                )
                conn.execute("UPDATE delivery_agents SET current_latitude = ?, current_longitude = ? WHERE agent_id = ?", (lat, lng, agent_id))
                conn.execute("UPDATE orders SET status = 'OutForDelivery' WHERE order_id = ?", (d_row["order_id"],))
            elif new_status == "Delivered":
                conn.execute(
                    "UPDATE deliveries SET status = 'Delivered', delivered_at = ?, delivery_notes = COALESCE(?, delivery_notes) WHERE delivery_id = ?",
                    (now_iso, notes.strip() or None, delivery_id),
                )
                conn.execute("UPDATE orders SET status = 'Delivered', delivered_at = ? WHERE order_id = ?", (now_iso, d_row["order_id"]))
                if d_row["payment_method"] == "CashOnDelivery" and d_row["payment_status"] == "Pending":
                    conn.execute("UPDATE orders SET payment_status = 'Paid' WHERE order_id = ?", (d_row["order_id"],))
                    conn.execute(
                        "UPDATE payments SET status = 'Success', paid_at = ? WHERE order_id = ?",
                        (now_iso, d_row["order_id"]),
                    )
                conn.execute(
                    "UPDATE delivery_agents SET active_deliveries_count = MAX(0, active_deliveries_count - 1) WHERE agent_id = ?",
                    (agent_id,),
                )
            elif new_status == "Failed":
                conn.execute(
                    "UPDATE deliveries SET status = 'Failed', delivery_notes = ? WHERE delivery_id = ?",
                    (notes.strip() or "Delivery attempt unsuccessful.", delivery_id),
                )

        self.events.notify(
            "DELIVERY_UPDATED",
            {
                "user_id": d_row["customer_id"],
                "actor_id": agent_id,
                "channel": "Push",
                "title": f"Delivery Update ({d_row['order_number']}): {new_status}",
                "message": f"Your courier updated order {d_row['order_number']} to {new_status}.",
                "entity_name": "deliveries",
                "entity_id": delivery_id,
            },
        )
        return True, f"Delivery for {d_row['order_number']} marked as {new_status}."
