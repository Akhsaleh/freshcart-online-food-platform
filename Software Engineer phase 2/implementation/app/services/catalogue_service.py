"""Module 2: Product Browsing, Search, Filtering, Details & Reviews Service (FR-6..10, NFR-1, NFR-2, NFR-29)."""

from __future__ import annotations

from typing import Any, Dict, List, Optional, Tuple

from app.patterns.singleton import DatabaseManager


class CatalogueService:
    """Queries categories, products, multi-criteria filters, food safety metadata, and verified reviews."""

    def __init__(self, db: DatabaseManager) -> None:
        self.db = db

    def list_categories(self) -> List[Dict[str, Any]]:
        conn = self.db.get_connection()
        try:
            rows = conn.execute(
                "SELECT * FROM categories WHERE is_active = 1 ORDER BY display_order ASC, category_id ASC"
            ).fetchall()
            return [dict(r) for r in rows]
        finally:
            conn.close()

    def list_brands(self) -> List[str]:
        conn = self.db.get_connection()
        try:
            rows = conn.execute(
                "SELECT DISTINCT brand FROM products WHERE is_active = 1 AND brand IS NOT NULL AND brand != '' ORDER BY brand"
            ).fetchall()
            return [r["brand"] for r in rows]
        finally:
            conn.close()

    def search_products(
        self,
        query: str = "",
        category_id: Optional[int] = None,
        brand: str = "",
        min_price: Optional[float] = None,
        max_price: Optional[float] = None,
        min_rating: Optional[float] = None,
        in_stock_only: bool = False,
        sort_by: str = "featured",
    ) -> List[Dict[str, Any]]:
        sql = """
            SELECT p.*, c.name_en AS category_name_en, c.name_ar AS category_name_ar,
                   v.store_name AS vendor_name,
                   COALESCE(p.discount_price, p.price) AS effective_price
            FROM products p
            JOIN categories c ON p.category_id = c.category_id
            JOIN vendors v ON p.vendor_id = v.vendor_id
            WHERE p.is_active = 1 AND v.is_active = 1
        """
        params: List[Any] = []

        if query.strip():
            like = f"%{query.strip()}%"
            sql += " AND (p.name_en LIKE ? OR p.name_ar LIKE ? OR p.description_en LIKE ? OR p.brand LIKE ?)"
            params.extend([like, like, like, like])
        if category_id:
            sql += " AND p.category_id = ?"
            params.append(category_id)
        if brand.strip():
            sql += " AND p.brand = ?"
            params.append(brand.strip())
        if min_price is not None:
            sql += " AND COALESCE(p.discount_price, p.price) >= ?"
            params.append(min_price)
        if max_price is not None:
            sql += " AND COALESCE(p.discount_price, p.price) <= ?"
            params.append(max_price)
        if min_rating is not None:
            sql += " AND p.avg_rating >= ?"
            params.append(min_rating)
        if in_stock_only:
            sql += " AND p.is_out_of_stock = 0 AND p.stock_quantity > 0"

        order_map = {
            "price_asc": "effective_price ASC",
            "price_desc": "effective_price DESC",
            "rating": "p.avg_rating DESC, p.total_reviews DESC",
            "newest": "p.product_id DESC",
            "featured": "p.is_out_of_stock ASC, p.avg_rating DESC, p.product_id ASC",
        }
        sql += f" ORDER BY {order_map.get(sort_by, order_map['featured'])}"

        conn = self.db.get_connection()
        try:
            rows = conn.execute(sql, params).fetchall()
            return [dict(r) for r in rows]
        finally:
            conn.close()

    def get_product_detail(self, product_id: int) -> Optional[Dict[str, Any]]:
        conn = self.db.get_connection()
        try:
            row = conn.execute(
                """
                SELECT p.*, c.name_en AS category_name_en, c.name_ar AS category_name_ar,
                       v.store_name AS vendor_name, v.rating AS vendor_rating,
                       COALESCE(p.discount_price, p.price) AS effective_price
                FROM products p
                JOIN categories c ON p.category_id = c.category_id
                JOIN vendors v ON p.vendor_id = v.vendor_id
                WHERE p.product_id = ?
                """,
                (product_id,),
            ).fetchone()
            if not row:
                return None
            product = dict(row)
            product["images"] = [
                dict(r)
                for r in conn.execute(
                    "SELECT * FROM product_images WHERE product_id = ? ORDER BY display_order ASC",
                    (product_id,),
                ).fetchall()
            ]
            product["reviews"] = [
                dict(r)
                for r in conn.execute(
                    """
                    SELECT pr.*, u.full_name AS reviewer_name
                    FROM product_reviews pr
                    JOIN users u ON pr.user_id = u.user_id
                    WHERE pr.product_id = ?
                    ORDER BY pr.created_at DESC
                    """,
                    (product_id,),
                ).fetchall()
            ]
            return product
        finally:
            conn.close()

    def can_user_review(self, user_id: int, product_id: int) -> Optional[int]:
        """Return an unreviewed Delivered order_id containing product_id, else None."""
        conn = self.db.get_connection()
        try:
            row = conn.execute(
                """
                SELECT o.order_id
                FROM orders o
                JOIN order_items oi ON o.order_id = oi.order_id
                WHERE o.customer_id = ? AND oi.product_id = ? AND o.status = 'Delivered'
                  AND NOT EXISTS (
                      SELECT 1 FROM product_reviews pr
                      WHERE pr.product_id = oi.product_id AND pr.user_id = o.customer_id AND pr.order_id = o.order_id
                  )
                ORDER BY o.order_id DESC LIMIT 1
                """,
                (user_id, product_id),
            ).fetchone()
            return int(row["order_id"]) if row else None
        finally:
            conn.close()

    def submit_review(self, user_id: int, product_id: int, rating: int, comment: str) -> Tuple[bool, str]:
        if not 1 <= rating <= 5:
            return False, "Rating must be between 1 and 5 stars."
        order_id = self.can_user_review(user_id, product_id)
        if not order_id:
            return False, "You can only review products from a delivered order (once per order)."

        with self.db.transaction() as conn:
            conn.execute(
                """
                INSERT INTO product_reviews (product_id, user_id, order_id, rating, comment)
                VALUES (?, ?, ?, ?, ?)
                """,
                (product_id, user_id, order_id, rating, comment.strip()),
            )
            stats = conn.execute(
                "SELECT AVG(rating) AS avg_r, COUNT(*) AS cnt FROM product_reviews WHERE product_id = ?",
                (product_id,),
            ).fetchone()
            conn.execute(
                "UPDATE products SET avg_rating = ?, total_reviews = ? WHERE product_id = ?",
                (round(float(stats["avg_r"]), 2), int(stats["cnt"]), product_id),
            )
        return True, "Thank you! Your verified review has been published."
