"""Module 6: Vendor Store, Product Inventory & Order Fulfillment Service (FR-32..35)."""

from __future__ import annotations

from datetime import datetime
from typing import Any, Dict, List, Optional, Tuple

from app.patterns.factory import PaymentProcessorFactory
from app.patterns.observer import EventManager
from app.patterns.singleton import DatabaseManager


class VendorService:
    """Allows vendors to manage their products, stock alerts, and incoming orders."""

    def __init__(self, db: DatabaseManager, events: EventManager) -> None:
        self.db = db
        self.events = events

    def get_dashboard_data(self, vendor_id: int) -> Dict[str, Any]:
        conn = self.db.get_connection()
        try:
            vendor = conn.execute("SELECT * FROM vendors WHERE vendor_id = ?", (vendor_id,)).fetchone()
            products = [
                dict(r)
                for r in conn.execute(
                    """
                    SELECT p.*, c.name_en AS category_name
                    FROM products p
                    JOIN categories c ON p.category_id = c.category_id
                    WHERE p.vendor_id = ?
                    ORDER BY p.is_out_of_stock DESC, p.stock_quantity ASC, p.product_id DESC
                    """,
                    (vendor_id,),
                ).fetchall()
            ]
            orders = [
                dict(r)
                for r in conn.execute(
                    """
                    SELECT o.*, u.full_name AS customer_name, u.phone AS customer_phone
                    FROM orders o
                    JOIN users u ON o.customer_id = u.user_id
                    WHERE o.vendor_id = ?
                    ORDER BY o.order_id DESC
                    """,
                    (vendor_id,),
                ).fetchall()
            ]
            low_stock = [p for p in products if 0 < p["stock_quantity"] <= p["low_stock_threshold"]]
            out_of_stock = [p for p in products if p["is_out_of_stock"] or p["stock_quantity"] == 0]
            revenue = round(sum(o["total_amount"] for o in orders if o["status"] not in ("Cancelled", "Rejected")), 2)
            return {
                "vendor": dict(vendor) if vendor else {},
                "products": products,
                "orders": orders,
                "low_stock_products": low_stock,
                "out_of_stock_products": out_of_stock,
                "revenue": revenue,
            }
        finally:
            conn.close()

    def create_product(self, vendor_id: int, data: Dict[str, Any]) -> Tuple[bool, str, Optional[int]]:
        stock_qty = max(0, int(data.get("stock_quantity", 0)))
        threshold = max(0, int(data.get("low_stock_threshold", 5)))
        price = float(data.get("price", 0))
        discount_raw = data.get("discount_price")
        discount_price = float(discount_raw) if discount_raw not in (None, "", 0, "0") else None
        is_out = 1 if stock_qty == 0 else 0
        img_url = data.get("primary_image_url") or "/static/img/products/tomatoes.svg"

        if not data.get("name_en", "").strip() or price <= 0:
            return False, "Product English name and positive price are required.", None

        with self.db.transaction() as conn:
            cur = conn.execute(
                """
                INSERT INTO products (
                    vendor_id, category_id, name_en, name_ar, description_en, description_ar,
                    brand, price, discount_price, stock_quantity, low_stock_threshold, is_out_of_stock,
                    ingredients, nutrition_info, allergen_info, expiry_date, primary_image_url
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    vendor_id,
                    int(data["category_id"]),
                    data["name_en"].strip(),
                    (data.get("name_ar") or data["name_en"]).strip(),
                    data.get("description_en", "").strip(),
                    data.get("description_ar", "").strip(),
                    data.get("brand", "FreshLocal").strip(),
                    price,
                    discount_price,
                    stock_qty,
                    threshold,
                    is_out,
                    data.get("ingredients", "100% Natural Ingredients"),
                    data.get("nutrition_info", "Standard Nutritional Profile"),
                    data.get("allergen_info", "None"),
                    data.get("expiry_date") or None,
                    img_url,
                ),
            )
            pid = int(cur.lastrowid)
            conn.execute("INSERT INTO product_images (product_id, image_url, display_order) VALUES (?, ?, 1)", (pid, img_url))

        self.events.notify(
            "STOCK_UPDATED",
            {
                "vendor_id": vendor_id,
                "actor_id": vendor_id,
                "product_id": pid,
                "product_name": data["name_en"].strip(),
                "stock_quantity": stock_qty,
                "low_stock_threshold": threshold,
                "entity_name": "products",
                "entity_id": pid,
            },
        )
        return True, f"Product '{data['name_en']}' added successfully.", pid

    def update_product(self, vendor_id: int, product_id: int, data: Dict[str, Any]) -> Tuple[bool, str]:
        stock_qty = max(0, int(data.get("stock_quantity", 0)))
        threshold = max(0, int(data.get("low_stock_threshold", 5)))
        price = float(data.get("price", 0))
        discount_raw = data.get("discount_price")
        discount_price = float(discount_raw) if discount_raw not in (None, "", 0, "0") else None
        is_out = 1 if stock_qty == 0 else 0

        with self.db.transaction() as conn:
            row = conn.execute("SELECT product_id FROM products WHERE product_id = ? AND vendor_id = ?", (product_id, vendor_id)).fetchone()
            if not row:
                return False, "Product not found or access denied."
            conn.execute(
                """
                UPDATE products
                SET category_id = ?, name_en = ?, name_ar = ?, description_en = ?, brand = ?,
                    price = ?, discount_price = ?, stock_quantity = ?, low_stock_threshold = ?,
                    is_out_of_stock = ?, ingredients = ?, nutrition_info = ?, allergen_info = ?,
                    expiry_date = ?, updated_at = CURRENT_TIMESTAMP
                WHERE product_id = ? AND vendor_id = ?
                """,
                (
                    int(data["category_id"]),
                    data["name_en"].strip(),
                    (data.get("name_ar") or data["name_en"]).strip(),
                    data.get("description_en", "").strip(),
                    data.get("brand", "").strip(),
                    price,
                    discount_price,
                    stock_qty,
                    threshold,
                    is_out,
                    data.get("ingredients", ""),
                    data.get("nutrition_info", ""),
                    data.get("allergen_info", ""),
                    data.get("expiry_date") or None,
                    product_id,
                    vendor_id,
                ),
            )
        self.events.notify(
            "STOCK_UPDATED",
            {
                "vendor_id": vendor_id,
                "actor_id": vendor_id,
                "product_id": product_id,
                "product_name": data["name_en"].strip(),
                "stock_quantity": stock_qty,
                "low_stock_threshold": threshold,
                "entity_name": "products",
                "entity_id": product_id,
            },
        )
        return True, "Product updated successfully."

    def update_stock(self, vendor_id: int, product_id: int, new_qty: int) -> Tuple[bool, str]:
        qty = max(0, int(new_qty))
        is_out = 1 if qty == 0 else 0
        with self.db.transaction() as conn:
            prod = conn.execute(
                "SELECT product_id, name_en, low_stock_threshold FROM products WHERE product_id = ? AND vendor_id = ?",
                (product_id, vendor_id),
            ).fetchone()
            if not prod:
                return False, "Product not found."
            conn.execute(
                "UPDATE products SET stock_quantity = ?, is_out_of_stock = ?, updated_at = CURRENT_TIMESTAMP WHERE product_id = ?",
                (qty, is_out, product_id),
            )
        self.events.notify(
            "STOCK_UPDATED",
            {
                "vendor_id": vendor_id,
                "actor_id": vendor_id,
                "product_id": product_id,
                "product_name": prod["name_en"],
                "stock_quantity": qty,
                "low_stock_threshold": prod["low_stock_threshold"],
                "entity_name": "products",
                "entity_id": product_id,
            },
        )
        status_msg = "marked Out of Stock (0 units)" if qty == 0 else f"updated to {qty} units"
        return True, f"Inventory for {prod['name_en']} {status_msg}."

    def delete_product(self, vendor_id: int, product_id: int) -> Tuple[bool, str]:
        with self.db.transaction() as conn:
            row = conn.execute("SELECT product_id FROM products WHERE product_id = ? AND vendor_id = ?", (product_id, vendor_id)).fetchone()
            if not row:
                return False, "Product not found."
            conn.execute("UPDATE products SET is_active = 0, is_out_of_stock = 1 WHERE product_id = ?", (product_id,))
        return True, "Product archived from active store catalogue."

    def update_order_status(self, vendor_id: int, order_id: int, action: str, reason: str = "") -> Tuple[bool, str]:
        with self.db.transaction() as conn:
            order = conn.execute("SELECT * FROM orders WHERE order_id = ? AND vendor_id = ?", (order_id, vendor_id)).fetchone()
            if not order:
                return False, "Order not found."

            if action == "accept" and order["status"] == "Confirmed":
                new_status = "Preparing"
            elif action == "ready" and order["status"] in ("Confirmed", "Preparing"):
                new_status = "ReadyForPickup"
            elif action == "reject" and order["status"] == "Confirmed":
                new_status = "Rejected"
                # Restore inventory & refund if paid online
                items = conn.execute("SELECT product_id, quantity FROM order_items WHERE order_id = ?", (order_id,)).fetchall()
                for it in items:
                    conn.execute(
                        "UPDATE products SET stock_quantity = stock_quantity + ?, is_out_of_stock = 0 WHERE product_id = ?",
                        (it["quantity"], it["product_id"]),
                    )
                if order["payment_status"] == "Paid":
                    pay = conn.execute("SELECT * FROM payments WHERE order_id = ?", (order_id,)).fetchone()
                    strategy = PaymentProcessorFactory.create(order["payment_method"])
                    ref = strategy.refund(pay["gateway_transaction_id"] or "", float(order["total_amount"]))
                    if ref.success:
                        conn.execute("UPDATE payments SET status = 'Refunded' WHERE payment_id = ?", (pay["payment_id"],))
                        conn.execute("UPDATE orders SET payment_status = 'Refunded' WHERE order_id = ?", (order_id,))
                        conn.execute(
                            """
                            INSERT INTO refunds (payment_id, order_id, amount, reason, status, gateway_refund_id, processed_by, completed_at)
                            VALUES (?, ?, ?, ?, 'Completed', ?, ?, CURRENT_TIMESTAMP)
                            """,
                            (pay["payment_id"], order_id, order["total_amount"], reason or "Vendor rejected order", ref.gateway_refund_id, vendor_id),
                        )
            else:
                return False, f"Invalid transition '{action}' from order status '{order['status']}'."

            conn.execute(
                "UPDATE orders SET status = ?, cancellation_reason = COALESCE(?, cancellation_reason) WHERE order_id = ?",
                (new_status, reason.strip() or None, order_id),
            )

        self.events.notify(
            "ORDER_STATUS_CHANGED",
            {
                "user_id": order["customer_id"],
                "actor_id": vendor_id,
                "channel": "Push",
                "title": f"Order {order['order_number']} -> {new_status}",
                "message": f"Store updated your order {order['order_number']} status to {new_status}.",
                "entity_name": "orders",
                "entity_id": order_id,
            },
        )
        return True, f"Order {order['order_number']} updated to {new_status}."
