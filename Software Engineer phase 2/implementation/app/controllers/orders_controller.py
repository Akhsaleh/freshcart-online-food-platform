"""Module 5 Controller: Customer Orders, Live Tracking, Electronic Invoice, Reorder & Cancel/Refund."""

from __future__ import annotations

from flask import Blueprint, current_app, flash, g, redirect, render_template, request, url_for

from app.controllers.helpers import login_required, role_required

orders_bp = Blueprint("orders", __name__)


@orders_bp.route("/orders")
@role_required("Customer")
def list_orders():
    order_svc = current_app.extensions["services"]["orders"]
    orders = order_svc.list_customer_orders(g.user["user_id"])
    return render_template("orders/list.html", orders=orders)


@orders_bp.route("/orders/<int:order_id>")
@login_required
def detail(order_id: int):
    order_svc = current_app.extensions["services"]["orders"]
    order = order_svc.get_order_detail(order_id, g.user["user_id"], g.user["role"])
    if not order:
        flash("Order not found or access denied.", "danger")
        return redirect(url_for("catalogue.home"))
    return render_template("orders/detail.html", order=order)


@orders_bp.route("/orders/<int:order_id>/invoice")
@login_required
def invoice(order_id: int):
    order_svc = current_app.extensions["services"]["orders"]
    order = order_svc.get_order_detail(order_id, g.user["user_id"], g.user["role"])
    if not order:
        flash("Invoice not found.", "danger")
        return redirect(url_for("catalogue.home"))
    return render_template("orders/invoice.html", order=order)


@orders_bp.route("/orders/<int:order_id>/cancel", methods=["POST"])
@role_required("Customer")
def cancel(order_id: int):
    order_svc = current_app.extensions["services"]["orders"]
    ok, msg = order_svc.cancel_order(order_id, g.user["user_id"], request.form.get("reason", ""))
    flash(msg, "success" if ok else "danger")
    return redirect(url_for("orders.detail", order_id=order_id))


@orders_bp.route("/orders/<int:order_id>/reorder", methods=["POST"])
@role_required("Customer")
def reorder(order_id: int):
    order_svc = current_app.extensions["services"]["orders"]
    ok, msg = order_svc.reorder(order_id, g.user["user_id"])
    flash(msg, "success" if ok else "warning")
    return redirect(url_for("cart.view_cart") if ok else url_for("orders.list_orders"))
