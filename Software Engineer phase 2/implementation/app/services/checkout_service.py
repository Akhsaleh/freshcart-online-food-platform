"""Module 4: Checkout, Promotions, Payment & Invoice Service (FR-15..23, NFR-7, NFR-15)."""

from __future__ import annotations

import random
from datetime import date, datetime
from typing import Any, Dict, List, Optional, Tuple

from app.patterns.factory import DiscountStrategyFactory, PaymentProcessorFactory
from app.patterns.observer import EventManager
from app.patterns.singleton import AppConfig, DatabaseManager
from app.services.cart_service import CartService


class CheckoutService:
    """Orchestrates delivery slots, promo discounts, payment strategies, invoices, and atomic checkout."""

    def __init__(self, db: DatabaseManager, events: EventManager, cart_service: CartService) -> None:
        self.db = db
        self.events = events
        self.cart_service = cart_service
        self.config = AppConfig.get_instance()

    def list_available_slots(self) -> List[Dict[str, Any]]:
        conn = self.db.get_connection()
        try:
            rows = conn.execute(
                """
                SELECT * FROM delivery_time_slots
                WHERE is_active = 1 AND current_orders < max_orders
                ORDER BY slot_date ASC, start_time ASC
                """
            ).fetchall()
            return [dict(r) for r in rows]
        finally:
            conn.close()

    def validate_promo_code(self, code: str, subtotal: float) -> Tuple[bool, str, Optional[Dict[str, Any]], float]:
        code_clean = code.strip().upper()
        if not code_clean:
            return False, "Please enter a promo code.", None, 0.0
        today_str = date.today().isoformat()
        conn = self.db.get_connection()
        try:
            promo = conn.execute("SELECT * FROM promotions WHERE UPPER(code) = ?", (code_clean,)).fetchone()
            if not promo or not promo["is_active"]:
                return False, "Invalid or inactive promo code.", None, 0.0
            if promo["end_date"] < today_str or promo["start_date"] > today_str:
                return False, f"Promo code {code_clean} has expired or is not active yet.", None, 0.0
            if promo["times_used"] >= promo["usage_limit"]:
                return False, f"Promo code {code_clean} has reached its usage limit.", None, 0.0
            if subtotal < float(promo["min_order_amount"]):
                return (
                    False,
                    f"Minimum order amount for {code_clean} is {promo['min_order_amount']:.2f} EGP.",
                    None,
                    0.0,
                )
            strategy = DiscountStrategyFactory.create(promo["discount_type"])
            discount = strategy.calculate_discount(
                subtotal, float(promo["discount_value"]), promo["max_discount_amount"]
            )
            return True, f"Promo {code_clean} applied (-{discount:.2f} EGP)!", dict(promo), discount
        finally:
            conn.close()

    def place_order(
        self,
        user_id: int,
        address_id: int,
        slot_id: int,
        payment_method: str,
        promo_code: str = "",
        payment_metadata: Optional[Dict[str, Any]] = None,
    ) -> Tuple[bool, str, Optional[Dict[str, Any]]]:
        summary = self.cart_service.get_cart_summary(user_id)
        if not summary["items"]:
            return False, "Your shopping cart is empty.", None

        # Verify stock before charging
        for item in summary["items"]:
            if item["is_out_of_stock"] or item["stock_quantity"] < item["quantity"]:
                return False, f"Insufficient stock for {item['name_en']} (available: {item['stock_quantity']}).", None

        subtotal = summary["subtotal"]
        promo_row = None
        discount_amount = 0.0
        if promo_code.strip():
            ok, msg, promo_row, discount_amount = self.validate_promo_code(promo_code, subtotal)
            if not ok:
                return False, msg, None

        taxable = max(0.0, round(subtotal - discount_amount, 2))
        tax_amount = round(taxable * self.config.vat_rate, 2)
        delivery_fee = summary["delivery_fee"]
        total_amount = round(taxable + tax_amount + delivery_fee, 2)

        # Execute Strategy Pattern via Factory Method
        try:
            strategy = PaymentProcessorFactory.create(payment_method)
        except ValueError as err:
            return False, str(err), None

        pay_result = strategy.pay(total_amount, payment_metadata or {})
        if not pay_result.success:
            self.events.notify(
                "PAYMENT_FAILED",
                {
                    "user_id": user_id,
                    "actor_id": user_id,
                    "channel": "Push",
                    "title": "Payment Failed",
                    "message": pay_result.message,
                    "entity_name": "payments",
                },
            )
            return False, pay_result.message, None

        vendor_id = int(summary["items"][0]["vendor_id"])
        stamp = datetime.now().strftime("%Y%m%d")
        suffix = f"{random.randint(1000, 9999)}"
        order_number = f"ORD-{stamp}-{suffix}"
        invoice_number = f"INV-{stamp}-{suffix}"

        stock_events: List[Dict[str, Any]] = []
        with self.db.transaction() as conn:
            addr = conn.execute(
                "SELECT address_id FROM addresses WHERE address_id = ? AND user_id = ?",
                (address_id, user_id),
            ).fetchone()
            if not addr:
                return False, "Invalid delivery address selected.", None

            slot = conn.execute(
                "SELECT slot_id, current_orders, max_orders FROM delivery_time_slots WHERE slot_id = ? AND is_active = 1",
                (slot_id,),
            ).fetchone()
            if not slot or slot["current_orders"] >= slot["max_orders"]:
                return False, "Selected delivery time slot is unavailable or full.", None

            cur = conn.execute(
                """
                INSERT INTO orders (
                    order_number, customer_id, vendor_id, address_id, slot_id, promo_id,
                    status, subtotal, tax_amount, delivery_fee, discount_amount, total_amount,
                    payment_method, payment_status
                ) VALUES (?, ?, ?, ?, ?, ?, 'Confirmed', ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    order_number,
                    user_id,
                    vendor_id,
                    address_id,
                    slot_id,
                    promo_row["promo_id"] if promo_row else None,
                    subtotal,
                    tax_amount,
                    delivery_fee,
                    discount_amount,
                    total_amount,
                    payment_method,
                    pay_result.payment_status,
                ),
            )
            order_id = int(cur.lastrowid)

            for item in summary["items"]:
                conn.execute(
                    """
                    INSERT INTO order_items (order_id, product_id, product_name_snapshot, unit_price, quantity, line_total)
                    VALUES (?, ?, ?, ?, ?, ?)
                    """,
                    (
                        order_id,
                        item["product_id"],
                        item["name_en"],
                        item["unit_price"],
                        item["quantity"],
                        item["line_total"],
                    ),
                )
                # Decrement stock and auto-flag Out of Stock at 0 (FR-34)
                p_row = conn.execute(
                    "SELECT stock_quantity, low_stock_threshold, vendor_id, name_en FROM products WHERE product_id = ?",
                    (item["product_id"],),
                ).fetchone()
                new_qty = max(0, int(p_row["stock_quantity"]) - int(item["quantity"]))
                out_flag = 1 if new_qty == 0 else 0
                conn.execute(
                    "UPDATE products SET stock_quantity = ?, is_out_of_stock = ?, updated_at = CURRENT_TIMESTAMP WHERE product_id = ?",
                    (new_qty, out_flag, item["product_id"]),
                )
                stock_events.append(
                    {
                        "vendor_id": p_row["vendor_id"],
                        "product_id": item["product_id"],
                        "product_name": p_row["name_en"],
                        "stock_quantity": new_qty,
                        "low_stock_threshold": p_row["low_stock_threshold"],
                    }
                )

            conn.execute(
                """
                INSERT INTO payments (order_id, method, amount, status, gateway_name, gateway_transaction_id, gateway_response_code, paid_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    order_id,
                    payment_method,
                    total_amount,
                    "Success" if pay_result.payment_status == "Paid" else "Pending",
                    pay_result.gateway_name,
                    pay_result.transaction_id,
                    pay_result.response_code,
                    datetime.now().isoformat() if pay_result.payment_status == "Paid" else None,
                ),
            )
            conn.execute(
                """
                INSERT INTO invoices (order_id, invoice_number, subtotal, tax_amount, delivery_fee, total_amount)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (order_id, invoice_number, subtotal, tax_amount, delivery_fee, total_amount),
            )
            conn.execute("UPDATE delivery_time_slots SET current_orders = current_orders + 1 WHERE slot_id = ?", (slot_id,))
            if promo_row:
                conn.execute("UPDATE promotions SET times_used = times_used + 1 WHERE promo_id = ?", (promo_row["promo_id"],))

            cart_row = conn.execute("SELECT cart_id FROM shopping_carts WHERE user_id = ?", (user_id,)).fetchone()
            if cart_row:
                conn.execute("DELETE FROM cart_items WHERE cart_id = ?", (cart_row["cart_id"],))

        # Trigger Observer events outside lock transaction
        self.events.notify(
            "ORDER_PLACED",
            {
                "user_id": user_id,
                "actor_id": user_id,
                "channel": "Email",
                "title": f"Order Confirmed: {order_number}",
                "message": f"Thank you! Order {order_number} totaling {total_amount:.2f} EGP has been confirmed. Invoice {invoice_number} issued.",
                "entity_name": "orders",
                "entity_id": order_id,
            },
        )
        self.events.notify(
            "VENDOR_NEW_ORDER",
            {
                "user_id": vendor_id,
                "actor_id": user_id,
                "channel": "Push",
                "title": f"New Incoming Order: {order_number}",
                "message": f"Order {order_number} ({total_amount:.2f} EGP) is ready for your review.",
                "entity_name": "orders",
                "entity_id": order_id,
            },
        )
        for se in stock_events:
            self.events.notify("STOCK_UPDATED", se)

        return True, f"Order {order_number} confirmed!", {
            "order_id": order_id,
            "order_number": order_number,
            "invoice_number": invoice_number,
            "total_amount": total_amount,
        }
