"""Module 3: Persistent Shopping Cart Service (FR-11..14)."""

from __future__ import annotations

from typing import Any, Dict, Tuple

from app.patterns.singleton import AppConfig, DatabaseManager


class CartService:
    """Manages persistent database shopping carts and automatic financial totals."""

    def __init__(self, db: DatabaseManager) -> None:
        self.db = db
        self.config = AppConfig.get_instance()

    def _ensure_cart_id(self, conn, user_id: int) -> int:
        row = conn.execute("SELECT cart_id FROM shopping_carts WHERE user_id = ?", (user_id,)).fetchone()
        if row:
            return int(row["cart_id"])
        cur = conn.execute("INSERT INTO shopping_carts (user_id) VALUES (?)", (user_id,))
        return int(cur.lastrowid)

    def get_cart_summary(self, user_id: int) -> Dict[str, Any]:
        conn = self.db.get_connection()
        try:
            cart_row = conn.execute("SELECT cart_id FROM shopping_carts WHERE user_id = ?", (user_id,)).fetchone()
            if not cart_row:
                return {
                    "cart_id": None,
                    "items": [],
                    "item_count": 0,
                    "subtotal": 0.0,
                    "tax_amount": 0.0,
                    "delivery_fee": 0.0,
                    "total": 0.0,
                }
            rows = conn.execute(
                """
                SELECT ci.cart_item_id, ci.quantity, p.product_id, p.name_en, p.name_ar,
                       p.price, p.discount_price, p.stock_quantity, p.is_out_of_stock,
                       p.primary_image_url, p.vendor_id, v.store_name AS vendor_name,
                       COALESCE(p.discount_price, p.price) AS unit_price
                FROM cart_items ci
                JOIN products p ON ci.product_id = p.product_id
                JOIN vendors v ON p.vendor_id = v.vendor_id
                WHERE ci.cart_id = ?
                ORDER BY ci.added_at DESC
                """,
                (cart_row["cart_id"],),
            ).fetchall()

            items = []
            subtotal = 0.0
            total_qty = 0
            for r in rows:
                item = dict(r)
                line_total = round(float(item["unit_price"]) * int(item["quantity"]), 2)
                item["line_total"] = line_total
                subtotal += line_total
                total_qty += int(item["quantity"])
                items.append(item)

            subtotal = round(subtotal, 2)
            tax_amount = round(subtotal * self.config.vat_rate, 2)
            delivery_fee = (
                0.0
                if subtotal == 0 or subtotal >= self.config.free_delivery_threshold
                else self.config.delivery_fee
            )
            total = round(subtotal + tax_amount + delivery_fee, 2)
            return {
                "cart_id": cart_row["cart_id"],
                "items": items,
                "item_count": total_qty,
                "subtotal": subtotal,
                "tax_amount": tax_amount,
                "delivery_fee": delivery_fee,
                "total": total,
            }
        finally:
            conn.close()

    def add_item(self, user_id: int, product_id: int, quantity: int = 1) -> Tuple[bool, str]:
        if quantity <= 0:
            return False, "Quantity must be at least 1."

        with self.db.transaction() as conn:
            product = conn.execute(
                "SELECT product_id, name_en, stock_quantity, is_out_of_stock, is_active FROM products WHERE product_id = ?",
                (product_id,),
            ).fetchone()
            if not product or not product["is_active"]:
                return False, "Product is no longer available."
            if product["is_out_of_stock"] or product["stock_quantity"] <= 0:
                return False, f"{product['name_en']} is currently Out of Stock."

            cart_id = self._ensure_cart_id(conn, user_id)
            existing = conn.execute(
                "SELECT cart_item_id, quantity FROM cart_items WHERE cart_id = ? AND product_id = ?",
                (cart_id, product_id),
            ).fetchone()
            new_qty = quantity + (int(existing["quantity"]) if existing else 0)
            if new_qty > int(product["stock_quantity"]):
                return False, f"Only {product['stock_quantity']} unit(s) of {product['name_en']} available in stock."

            if existing:
                conn.execute("UPDATE cart_items SET quantity = ? WHERE cart_item_id = ?", (new_qty, existing["cart_item_id"]))
            else:
                conn.execute("INSERT INTO cart_items (cart_id, product_id, quantity) VALUES (?, ?, ?)", (cart_id, product_id, new_qty))
            conn.execute("UPDATE shopping_carts SET updated_at = CURRENT_TIMESTAMP WHERE cart_id = ?", (cart_id,))
        return True, f"Added {product['name_en']} to your shopping cart."

    def update_quantity(self, user_id: int, cart_item_id: int, quantity: int) -> Tuple[bool, str]:
        if quantity <= 0:
            return self.remove_item(user_id, cart_item_id)

        with self.db.transaction() as conn:
            row = conn.execute(
                """
                SELECT ci.cart_item_id, p.stock_quantity, p.name_en, sc.cart_id
                FROM cart_items ci
                JOIN shopping_carts sc ON ci.cart_id = sc.cart_id
                JOIN products p ON ci.product_id = p.product_id
                WHERE ci.cart_item_id = ? AND sc.user_id = ?
                """,
                (cart_item_id, user_id),
            ).fetchone()
            if not row:
                return False, "Cart item not found."
            if quantity > int(row["stock_quantity"]):
                return False, f"Only {row['stock_quantity']} unit(s) of {row['name_en']} available."
            conn.execute("UPDATE cart_items SET quantity = ? WHERE cart_item_id = ?", (quantity, cart_item_id))
            conn.execute("UPDATE shopping_carts SET updated_at = CURRENT_TIMESTAMP WHERE cart_id = ?", (row["cart_id"],))
        return True, "Cart updated."

    def remove_item(self, user_id: int, cart_item_id: int) -> Tuple[bool, str]:
        with self.db.transaction() as conn:
            cart = conn.execute("SELECT cart_id FROM shopping_carts WHERE user_id = ?", (user_id,)).fetchone()
            if not cart:
                return False, "Shopping cart not found."
            conn.execute("DELETE FROM cart_items WHERE cart_item_id = ? AND cart_id = ?", (cart_item_id, cart["cart_id"]))
            conn.execute("UPDATE shopping_carts SET updated_at = CURRENT_TIMESTAMP WHERE cart_id = ?", (cart["cart_id"],))
        return True, "Item removed from cart."

    def clear_cart(self, user_id: int) -> None:
        with self.db.transaction() as conn:
            cart = conn.execute("SELECT cart_id FROM shopping_carts WHERE user_id = ?", (user_id,)).fetchone()
            if cart:
                conn.execute("DELETE FROM cart_items WHERE cart_id = ?", (cart["cart_id"],))
