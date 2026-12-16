"""Bilingual English/Arabic (RTL) UI dictionary and shared MVC controller decorators."""

from __future__ import annotations

import secrets
from functools import wraps
from typing import Any, Callable, Dict

from flask import abort, current_app, flash, g, redirect, request, session, url_for

TRANSLATIONS: Dict[str, Dict[str, str]] = {
    "en": {
        "brand": "FreshCart",
        "tagline": "Farm-Fresh Groceries Delivered to Your Door",
        "nav_home": "Storefront",
        "nav_catalogue": "Catalogue",
        "nav_cart": "Cart",
        "nav_orders": "My Orders",
        "nav_support": "Support",
        "nav_vendor": "Vendor Hub",
        "nav_delivery": "Delivery Portal",
        "nav_admin": "Admin Console",
        "nav_notifications": "Alerts",
        "nav_profile": "Profile",
        "nav_login": "Sign In",
        "nav_register": "Register",
        "nav_logout": "Sign Out",
        "search_placeholder": "Search organic tomatoes, milk, sourdough...",
        "search_btn": "Search",
        "all_categories": "All Categories",
        "add_to_cart": "Add to Cart",
        "out_of_stock": "Out of Stock",
        "low_stock": "Low Stock",
        "currency": "EGP",
        "lang_switch": "العربية",
    },
    "ar": {
        "brand": "فريش كارت",
        "tagline": "بقالة وأطعمة طازجة تصلك حتى باب المنزل",
        "nav_home": "الرئيسية",
        "nav_catalogue": "المنتجات",
        "nav_cart": "السلة",
        "nav_orders": "طلباتي",
        "nav_support": "الدعم",
        "nav_vendor": "لوحة التاجر",
        "nav_delivery": "بوابة المندوب",
        "nav_admin": "لوحة الإدارة",
        "nav_notifications": "الإشعارات",
        "nav_profile": "حسابي",
        "nav_login": "تسجيل الدخول",
        "nav_register": "إنشاء حساب",
        "nav_logout": "خروج",
        "search_placeholder": "ابحث عن طماطم، حليب، مخبوزات...",
        "search_btn": "بحث",
        "all_categories": "كل الأقسام",
        "add_to_cart": "أضف للسلة",
        "out_of_stock": "نفذت الكمية",
        "low_stock": "كمية محدودة",
        "currency": "ج.م",
        "lang_switch": "English",
    },
}


def get_csrf_token() -> str:
    if "_csrf_token" not in session:
        session["_csrf_token"] = secrets.token_hex(16)
    return session["_csrf_token"]


def validate_csrf() -> None:
    if request.method == "POST":
        if current_app.config.get("WTF_CSRF_ENABLED", True) is False:
            return
        token = session.get("_csrf_token")
        form_token = request.form.get("csrf_token") or request.headers.get("X-CSRF-Token")
        if not token or token != form_token:
            abort(400, description="Invalid or missing CSRF security token.")


def login_required(f: Callable[..., Any]) -> Callable[..., Any]:
    @wraps(f)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        if not g.user:
            flash("Please sign in to access this page.", "warning")
            return redirect(url_for("auth.login", next=request.path))
        return f(*args, **kwargs)

    return wrapper


def role_required(*roles: str) -> Callable[..., Any]:
    def decorator(f: Callable[..., Any]) -> Callable[..., Any]:
        @wraps(f)
        def wrapper(*args: Any, **kwargs: Any) -> Any:
            if not g.user:
                flash("Please sign in first.", "warning")
                return redirect(url_for("auth.login", next=request.path))
            if g.user["role"] not in roles:
                abort(403)
            return f(*args, **kwargs)

        return wrapper

    return decorator
