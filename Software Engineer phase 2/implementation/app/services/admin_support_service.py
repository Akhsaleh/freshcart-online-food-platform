"""Module 8: Platform Administration, Dispatch, Promotions, Reports & Support Service (FR-29, FR-36..41, NFR-27)."""

from __future__ import annotations

import random
from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional, Tuple

from app.patterns.factory import ReportGeneratorFactory
from app.patterns.observer import EventManager
from app.patterns.singleton import DatabaseManager


class AdminSupportService:
    """Handles Admin operations (users, categories, vendors, dispatch, promos, reports) and Customer Support tickets."""

    def __init__(self, db: DatabaseManager, events: EventManager) -> None:
        self.db = db
        self.events = events

    def get_admin_overview(self) -> Dict[str, Any]:
        conn = self.db.get_connection()
        try:
            kpis = {
                "total_users": conn.execute("SELECT COUNT(*) FROM users WHERE status != 'Deleted'").fetchone()[0],
                "total_orders": conn.execute("SELECT COUNT(*) FROM orders").fetchone()[0],
                "active_products": conn.execute("SELECT COUNT(*) FROM products WHERE is_active = 1").fetchone()[0],
                "open_tickets": conn.execute("SELECT COUNT(*) FROM support_tickets WHERE status IN ('Open', 'InProgress')").fetchone()[0],
                "total_revenue": round(
                    conn.execute("SELECT COALESCE(SUM(total_amount), 0) FROM orders WHERE status NOT IN ('Cancelled', 'Rejected')").fetchone()[0],
                    2,
                ),
            }
            ready_orders = [
                dict(r)
                for r in conn.execute(
                    """
                    SELECT o.*, u.full_name AS customer_name, v.store_name AS vendor_name, a.city, a.street
                    FROM orders o
                    JOIN users u ON o.customer_id = u.user_id
                    JOIN vendors v ON o.vendor_id = v.vendor_id
                    JOIN addresses a ON o.address_id = a.address_id
                    WHERE o.status IN ('Confirmed', 'Preparing', 'ReadyForPickup')
                      AND NOT EXISTS (SELECT 1 FROM deliveries d WHERE d.order_id = o.order_id)
                    ORDER BY o.order_id DESC
                    """
                ).fetchall()
            ]
            agents = [
                dict(r)
                for r in conn.execute(
                    """
                    SELECT da.*, u.full_name, u.phone
                    FROM delivery_agents da
                    JOIN users u ON da.agent_id = u.user_id
                    WHERE u.status = 'Active'
                    ORDER BY da.is_available DESC, da.active_deliveries_count ASC
                    """
                ).fetchall()
            ]
            users = [dict(r) for r in conn.execute("SELECT * FROM users ORDER BY user_id ASC").fetchall()]
            categories = [dict(r) for r in conn.execute("SELECT * FROM categories ORDER BY display_order ASC, category_id ASC").fetchall()]
            vendors = [
                dict(r)
                for r in conn.execute(
                    """
                    SELECT v.*, u.full_name AS owner_name, u.email, u.status AS user_status
                    FROM vendors v JOIN users u ON v.vendor_id = u.user_id
                    ORDER BY v.vendor_id ASC
                    """
                ).fetchall()
            ]
            promotions = [dict(r) for r in conn.execute("SELECT * FROM promotions ORDER BY promo_id DESC").fetchall()]
            tickets = [
                dict(r)
                for r in conn.execute(
                    """
                    SELECT t.*, u.full_name AS customer_name, o.order_number
                    FROM support_tickets t
                    JOIN users u ON t.user_id = u.user_id
                    LEFT JOIN orders o ON t.order_id = o.order_id
                    ORDER BY t.ticket_id DESC
                    """
                ).fetchall()
            ]
            audit_logs = [
                dict(r)
                for r in conn.execute(
                    """
                    SELECT al.*, u.full_name AS actor_name
                    FROM audit_logs al
                    LEFT JOIN users u ON al.user_id = u.user_id
                    ORDER BY al.log_id DESC LIMIT 30
                    """
                ).fetchall()
            ]
            return {
                "kpis": kpis,
                "ready_orders": ready_orders,
                "agents": agents,
                "users": users,
                "categories": categories,
                "vendors": vendors,
                "promotions": promotions,
                "tickets": tickets,
                "audit_logs": audit_logs,
            }
        finally:
            conn.close()

    def update_user_status(self, admin_id: int, target_user_id: int, new_status: str) -> Tuple[bool, str]:
        if new_status not in ("Active", "Suspended", "Deleted"):
            return False, "Invalid account status."
        if admin_id == target_user_id:
            return False, "Administrators cannot suspend or delete their own active session."
        with self.db.transaction() as conn:
            conn.execute("UPDATE users SET status = ?, updated_at = CURRENT_TIMESTAMP WHERE user_id = ?", (new_status, target_user_id))
        self.events.notify(
            "ADMIN_USER_STATUS",
            {"actor_id": admin_id, "entity_name": "users", "entity_id": target_user_id, "details": f"Changed user status to {new_status}."},
        )
        return True, f"User #{target_user_id} status changed to {new_status}."

    def toggle_vendor_active(self, admin_id: int, vendor_id: int) -> Tuple[bool, str]:
        with self.db.transaction() as conn:
            row = conn.execute("SELECT is_active, store_name FROM vendors WHERE vendor_id = ?", (vendor_id,)).fetchone()
            if not row:
                return False, "Vendor not found."
            new_state = 0 if row["is_active"] else 1
            conn.execute("UPDATE vendors SET is_active = ? WHERE vendor_id = ?", (new_state, vendor_id))
        return True, f"Store '{row['store_name']}' is now {'Active' if new_state else 'Inactive'}."

    def create_category(self, admin_id: int, name_en: str, name_ar: str) -> Tuple[bool, str]:
        if not name_en.strip():
            return False, "English category name is required."
        with self.db.transaction() as conn:
            order_idx = conn.execute("SELECT COALESCE(MAX(display_order), 0) + 1 FROM categories").fetchone()[0]
            conn.execute(
                "INSERT INTO categories (name_en, name_ar, icon_url, display_order, is_active) VALUES (?, ?, '/static/img/products/tomatoes.svg', ?, 1)",
                (name_en.strip(), (name_ar or name_en).strip(), order_idx),
            )
        return True, f"Category '{name_en.strip()}' added."

    def assign_delivery(self, admin_id: int, order_id: int, agent_id: int) -> Tuple[bool, str]:
        with self.db.transaction() as conn:
            order = conn.execute("SELECT order_id, order_number, customer_id FROM orders WHERE order_id = ?", (order_id,)).fetchone()
            agent = conn.execute("SELECT agent_id, current_latitude, current_longitude FROM delivery_agents WHERE agent_id = ?", (agent_id,)).fetchone()
            if not order or not agent:
                return False, "Invalid order or delivery agent."
            existing = conn.execute("SELECT delivery_id FROM deliveries WHERE order_id = ?", (order_id,)).fetchone()
            if existing:
                return False, "This order has already been assigned to a delivery agent."
            eta = (datetime.now() + timedelta(minutes=25)).strftime("%Y-%m-%d %H:%M")
            conn.execute(
                """
                INSERT INTO deliveries (order_id, delivery_agent_id, assigned_by, status, current_latitude, current_longitude, estimated_arrival_time)
                VALUES (?, ?, ?, 'Assigned', ?, ?, ?)
                """,
                (order_id, agent_id, admin_id, agent["current_latitude"] or 30.0444, agent["current_longitude"] or 31.2357, eta),
            )
            conn.execute("UPDATE delivery_agents SET active_deliveries_count = active_deliveries_count + 1 WHERE agent_id = ?", (agent_id,))

        self.events.notify(
            "DELIVERY_ASSIGNED",
            {
                "user_id": agent_id,
                "actor_id": admin_id,
                "channel": "Push",
                "title": f"New Delivery Assigned: {order['order_number']}",
                "message": f"You have been assigned order {order['order_number']} for pickup and delivery.",
                "entity_name": "deliveries",
                "entity_id": order_id,
            },
        )
        return True, f"Assigned order {order['order_number']} to Delivery Agent #{agent_id}."

    def create_promotion(
        self,
        admin_id: int,
        code: str,
        discount_type: str,
        discount_value: float,
        min_order_amount: float,
        max_discount_amount: Optional[float],
        start_date: str,
        end_date: str,
        usage_limit: int,
    ) -> Tuple[bool, str]:
        code_clean = code.strip().upper()
        if not code_clean or discount_value <= 0:
            return False, "Promo code and positive discount value are required."
        with self.db.transaction() as conn:
            dup = conn.execute("SELECT promo_id FROM promotions WHERE UPPER(code) = ?", (code_clean,)).fetchone()
            if dup:
                return False, f"Promo code '{code_clean}' already exists."
            conn.execute(
                """
                INSERT INTO promotions (code, discount_type, discount_value, min_order_amount, max_discount_amount, start_date, end_date, usage_limit, is_active, created_by)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, 1, ?)
                """,
                (
                    code_clean,
                    discount_type if discount_type in ("PERCENTAGE", "FIXED") else "PERCENTAGE",
                    discount_value,
                    max(0.0, min_order_amount),
                    max_discount_amount,
                    start_date,
                    end_date,
                    max(1, usage_limit),
                    admin_id,
                ),
            )
        self.events.notify(
            "PROMOTION_CREATED",
            {"actor_id": admin_id, "entity_name": "promotions", "details": f"Created promo code {code_clean} ({discount_type} {discount_value})."},
        )
        return True, f"Promotion '{code_clean}' created."

    def generate_report(self, report_type: str) -> Dict[str, Any]:
        generator = ReportGeneratorFactory.create(report_type)
        conn = self.db.get_connection()
        try:
            data = generator.generate(conn)
            data["csv"] = generator.to_csv(data)
            return data
        finally:
            conn.close()

    # Customer Support Tickets (FR-40, FR-41)
    def list_user_tickets(self, user_id: int) -> List[Dict[str, Any]]:
        conn = self.db.get_connection()
        try:
            tickets = [
                dict(r)
                for r in conn.execute(
                    """
                    SELECT t.*, o.order_number
                    FROM support_tickets t
                    LEFT JOIN orders o ON t.order_id = o.order_id
                    WHERE t.user_id = ?
                    ORDER BY t.ticket_id DESC
                    """,
                    (user_id,),
                ).fetchall()
            ]
            for t in tickets:
                t["responses"] = [
                    dict(rr)
                    for rr in conn.execute(
                        """
                        SELECT tr.*, u.full_name AS responder_name, u.role AS responder_role
                        FROM ticket_responses tr
                        JOIN users u ON tr.responder_id = u.user_id
                        WHERE tr.ticket_id = ? AND tr.is_internal_note = 0
                        ORDER BY tr.response_id ASC
                        """,
                        (t["ticket_id"],),
                    ).fetchall()
                ]
            return tickets
        finally:
            conn.close()

    def create_ticket(
        self,
        user_id: int,
        ticket_type: str,
        issue_category: str,
        subject: str,
        description: str,
        order_id: Optional[int] = None,
        priority: str = "Medium",
    ) -> Tuple[bool, str, Optional[str]]:
        if not subject.strip() or not description.strip():
            return False, "Subject and description are required.", None
        ticket_number = f"TKT-{datetime.now().strftime('%Y%m%d')}-{random.randint(1000, 9999)}"
        with self.db.transaction() as conn:
            cur = conn.execute(
                """
                INSERT INTO support_tickets (ticket_number, user_id, order_id, ticket_type, issue_category, subject, description, priority)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    ticket_number,
                    user_id,
                    order_id,
                    ticket_type if ticket_type in ("Complaint", "Inquiry", "OrderIssue") else "Inquiry",
                    issue_category if issue_category in ("MissingItem", "DamagedItem", "ExpiredItem", "LateDelivery", "PaymentIssue", "General") else "General",
                    subject.strip(),
                    description.strip(),
                    priority if priority in ("Low", "Medium", "High", "Urgent") else "Medium",
                ),
            )
            tid = int(cur.lastrowid)
        self.events.notify(
            "TICKET_CREATED",
            {"actor_id": user_id, "entity_name": "support_tickets", "entity_id": tid, "details": f"Opened ticket {ticket_number}: {subject.strip()}"},
        )
        return True, f"Support ticket {ticket_number} submitted.", ticket_number

    def respond_to_ticket(self, admin_id: int, ticket_id: int, response_text: str, new_status: str) -> Tuple[bool, str]:
        if not response_text.strip():
            return False, "Response message cannot be empty."
        if new_status not in ("Open", "InProgress", "Resolved", "Closed"):
            new_status = "InProgress"
        with self.db.transaction() as conn:
            ticket = conn.execute("SELECT * FROM support_tickets WHERE ticket_id = ?", (ticket_id,)).fetchone()
            if not ticket:
                return False, "Support ticket not found."
            conn.execute(
                "INSERT INTO ticket_responses (ticket_id, responder_id, response_text) VALUES (?, ?, ?)",
                (ticket_id, admin_id, response_text.strip()),
            )
            resolved_at = datetime.now().isoformat() if new_status in ("Resolved", "Closed") else None
            conn.execute(
                "UPDATE support_tickets SET status = ?, assigned_to = ?, resolved_at = COALESCE(?, resolved_at) WHERE ticket_id = ?",
                (new_status, admin_id, resolved_at, ticket_id),
            )

        self.events.notify(
            "TICKET_UPDATED",
            {
                "user_id": ticket["user_id"],
                "actor_id": admin_id,
                "channel": "Email",
                "title": f"Support Update: {ticket['ticket_number']}",
                "message": f"Ticket {ticket['ticket_number']} status is now {new_status}: {response_text.strip()}",
                "entity_name": "support_tickets",
                "entity_id": ticket_id,
            },
        )
        return True, f"Response sent and ticket {ticket['ticket_number']} updated to {new_status}."

    def list_notifications(self, user_id: int) -> List[Dict[str, Any]]:
        conn = self.db.get_connection()
        try:
            rows = conn.execute(
                "SELECT * FROM notifications WHERE user_id = ? ORDER BY notification_id DESC LIMIT 30",
                (user_id,),
            ).fetchall()
            return [dict(r) for r in rows]
        finally:
            conn.close()

    def mark_notifications_read(self, user_id: int) -> None:
        with self.db.transaction() as conn:
            conn.execute("UPDATE notifications SET is_read = 1 WHERE user_id = ?", (user_id,))
