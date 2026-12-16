"""Module 3 & 4 Controllers: Shopping Cart, Checkout, Promo Validation & Electronic Invoice."""

from __future__ import annotations

from flask import Blueprint, current_app, flash, g, jsonify, redirect, render_template, request, url_for

from app.controllers.helpers import role_required

cart_bp = Blueprint("cart", __name__)
checkout_bp = Blueprint("checkout", __name__)


@cart_bp.route("/cart")
@role_required("Customer")
def view_cart():
    cart_svc = current_app.extensions["services"]["cart"]
    summary = cart_svc.get_cart_summary(g.user["user_id"])
    return render_template("cart/cart.html", cart=summary)


@cart_bp.route("/cart/add", methods=["POST"])
@role_required("Customer")
def add_to_cart():
    cart_svc = current_app.extensions["services"]["cart"]
    product_id = request.form.get("product_id", type=int, default=0)
    quantity = request.form.get("quantity", type=int, default=1)
    ok, msg = cart_svc.add_item(g.user["user_id"], product_id, quantity)
    flash(msg, "success" if ok else "danger")
    return redirect(request.referrer or url_for("cart.view_cart"))


@cart_bp.route("/cart/update/<int:item_id>", methods=["POST"])
@role_required("Customer")
def update_item(item_id: int):
    cart_svc = current_app.extensions["services"]["cart"]
    qty = request.form.get("quantity", type=int, default=1)
    ok, msg = cart_svc.update_quantity(g.user["user_id"], item_id, qty)
    flash(msg, "success" if ok else "danger")
    return redirect(url_for("cart.view_cart"))


@cart_bp.route("/cart/remove/<int:item_id>", methods=["POST"])
@role_required("Customer")
def remove_item(item_id: int):
    cart_svc = current_app.extensions["services"]["cart"]
    ok, msg = cart_svc.remove_item(g.user["user_id"], item_id)
    flash(msg, "info" if ok else "danger")
    return redirect(url_for("cart.view_cart"))


@checkout_bp.route("/checkout", methods=["GET", "POST"])
@role_required("Customer")
def checkout():
    svcs = current_app.extensions["services"]
    cart_svc = svcs["cart"]
    checkout_svc = svcs["checkout"]
    auth_svc = svcs["auth"]

    summary = cart_svc.get_cart_summary(g.user["user_id"])
    if not summary["items"]:
        flash("Add items to your cart before checking out.", "warning")
        return redirect(url_for("catalogue.products"))

    addresses = auth_svc.list_addresses(g.user["user_id"])
    slots = checkout_svc.list_available_slots()
    promo_code = request.values.get("promo_code", "").strip()
    discount_amount = 0.0
    promo_feedback = None

    if promo_code:
        ok, msg, _, disc = checkout_svc.validate_promo_code(promo_code, summary["subtotal"])
        promo_feedback = (ok, msg)
        if ok:
            discount_amount = disc

    if request.method == "POST" and request.form.get("action") == "apply_promo":
        return render_template(
            "checkout/checkout.html",
            cart=summary,
            addresses=addresses,
            slots=slots,
            promo_code=promo_code,
            discount_amount=discount_amount,
            promo_feedback=promo_feedback,
        )

    if request.method == "POST":
        address_id = request.form.get("address_id", type=int)
        # Optional inline new address creation during checkout (FR-15)
        if not address_id and request.form.get("new_street", "").strip():
            address_id = auth_svc.add_address(
                user_id=g.user["user_id"],
                label=request.form.get("new_label", "Delivery"),
                street=request.form.get("new_street", ""),
                city=request.form.get("new_city", "Cairo"),
                building_no=request.form.get("new_building", ""),
                is_default=True,
            )
        slot_id = request.form.get("slot_id", type=int, default=0)
        payment_method = request.form.get("payment_method", "CreditCard")
        meta = {
            "card_last4": request.form.get("card_last4", "4242"),
            "wallet_phone": request.form.get("wallet_phone", g.user["phone"]),
        }
        if not address_id or not slot_id:
            flash("Please choose a delivery address and delivery time slot.", "danger")
        else:
            ok, msg, result = checkout_svc.place_order(
                user_id=g.user["user_id"],
                address_id=address_id,
                slot_id=slot_id,
                payment_method=payment_method,
                promo_code=promo_code,
                payment_metadata=meta,
            )
            if ok and result:
                flash(msg, "success")
                return redirect(url_for("orders.detail", order_id=result["order_id"]))
            flash(msg, "danger")

    return render_template(
        "checkout/checkout.html",
        cart=summary,
        addresses=addresses,
        slots=slots,
        promo_code=promo_code,
        discount_amount=discount_amount,
        promo_feedback=promo_feedback,
    )


@checkout_bp.route("/api/validate-promo")
@role_required("Customer")
def api_validate_promo():
    svcs = current_app.extensions["services"]
    code = request.args.get("code", "")
    summary = svcs["cart"].get_cart_summary(g.user["user_id"])
    ok, msg, _, disc = svcs["checkout"].validate_promo_code(code, summary["subtotal"])
    return jsonify({"valid": ok, "message": msg, "discount": disc})
