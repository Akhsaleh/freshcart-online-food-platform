"""Module 2 Controller: Storefront, Category Browsing, Search, Filters & Product Details."""

from __future__ import annotations

from flask import Blueprint, current_app, flash, g, redirect, render_template, request, url_for

from app.controllers.helpers import login_required

catalogue_bp = Blueprint("catalogue", __name__)


@catalogue_bp.route("/")
def home():
    cat_svc = current_app.extensions["services"]["catalogue"]
    categories = cat_svc.list_categories()
    featured = cat_svc.search_products(in_stock_only=False, sort_by="rating")[:8]
    return render_template("catalogue/home.html", categories=categories, products=featured)


@catalogue_bp.route("/products")
def products():
    cat_svc = current_app.extensions["services"]["catalogue"]
    q = request.args.get("q", "")
    category_id = request.args.get("category_id", type=int)
    brand = request.args.get("brand", "")
    min_price = request.args.get("min_price", type=float)
    max_price = request.args.get("max_price", type=float)
    min_rating = request.args.get("min_rating", type=float)
    in_stock_only = request.args.get("in_stock") == "1"
    sort_by = request.args.get("sort", "featured")

    items = cat_svc.search_products(
        query=q,
        category_id=category_id,
        brand=brand,
        min_price=min_price,
        max_price=max_price,
        min_rating=min_rating,
        in_stock_only=in_stock_only,
        sort_by=sort_by,
    )
    return render_template(
        "catalogue/products.html",
        products=items,
        categories=cat_svc.list_categories(),
        brands=cat_svc.list_brands(),
        filters={
            "q": q,
            "category_id": category_id,
            "brand": brand,
            "min_price": min_price,
            "max_price": max_price,
            "min_rating": min_rating,
            "in_stock": in_stock_only,
            "sort": sort_by,
        },
    )


@catalogue_bp.route("/products/<int:product_id>", methods=["GET", "POST"])
def detail(product_id: int):
    cat_svc = current_app.extensions["services"]["catalogue"]
    if request.method == "POST":
        if not g.user:
            return redirect(url_for("auth.login", next=request.path))
        rating = request.form.get("rating", type=int, default=5)
        comment = request.form.get("comment", "")
        ok, msg = cat_svc.submit_review(g.user["user_id"], product_id, rating, comment)
        flash(msg, "success" if ok else "danger")
        return redirect(url_for("catalogue.detail", product_id=product_id))

    product = cat_svc.get_product_detail(product_id)
    if not product:
        flash("Product not found.", "warning")
        return redirect(url_for("catalogue.products"))

    can_review = False
    if g.user and g.user["role"] == "Customer":
        can_review = cat_svc.can_user_review(g.user["user_id"], product_id) is not None
    return render_template("catalogue/detail.html", product=product, can_review=can_review)
