"""Domain models for Categories, Products, Images, and Reviews."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional


@dataclass
class Category:
    category_id: Optional[int]
    name_en: str
    name_ar: str
    parent_id: Optional[int] = None
    icon_url: Optional[str] = None
    display_order: int = 0
    is_active: bool = True


@dataclass
class Product:
    product_id: Optional[int]
    vendor_id: int
    category_id: int
    name_en: str
    name_ar: str
    price: float
    stock_quantity: int
    description_en: str = ""
    description_ar: str = ""
    brand: str = ""
    discount_price: Optional[float] = None
    low_stock_threshold: int = 5
    is_out_of_stock: bool = False
    ingredients: str = ""
    nutrition_info: str = ""
    allergen_info: str = ""
    expiry_date: Optional[str] = None
    primary_image_url: Optional[str] = None
    avg_rating: float = 0.0
    total_reviews: int = 0
    is_active: bool = True

    def effective_price(self) -> float:
        if self.discount_price is not None and 0 < self.discount_price < self.price:
            return float(self.discount_price)
        return float(self.price)

    def is_in_stock(self) -> bool:
        return not self.is_out_of_stock and self.stock_quantity > 0

    def is_low_stock(self) -> bool:
        return 0 < self.stock_quantity <= self.low_stock_threshold


@dataclass
class ProductImage:
    image_id: Optional[int]
    product_id: int
    image_url: str
    display_order: int = 0


@dataclass
class ProductReview:
    review_id: Optional[int]
    product_id: int
    user_id: int
    order_id: int
    rating: int
    comment: str = ""
    created_at: Optional[str] = None
