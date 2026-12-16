"""Module 6, 7 & 8 Controllers: Vendor Hub, Delivery Portal, Admin Console, Support & Notifications."""

from __future__ import annotations

from flask import Blueprint, Response, current_app, flash, g, redirect, render_template, request, url_for

from app.controllers.helpers import login_required, role_required

vendor_bp = Blueprint("vendor", __name__)
delivery_bp = Blueprint("delivery", __name__)
admin_bp = Blueprint("admin", __name__)
support_bp = Blueprint("support", __name__)


# ---------------- MODULE 6: VENDOR HUB ----------------
@vendor_bp.route("/vendor")
@role_required("Vendor")
def dashboard():
    svcs = current_app.extensions["services"]
    data = svcs["vendor"].get_dashboard_data(g.user["user_id"])
    categories = svcs["catalogue"].list_categories()
    return render_template("vendor/dashboard.html", data=data, categories=categories)


@vendor_bp.route("/vendor/products/add", methods=["POST"])
@role_required("Vendor")
def add_product():
    vendor_svc = current_app.extensions["services"]["vendor"]
    ok, msg, _ = vendor_svc.create_product(g.user["user_id"], request.form.to_dict())
    flash(msg, "success" if ok else "danger")
    return redirect(url_for("vendor.dashboard"))


@vendor_bp.route("/vendor/products/<int:product_id>/stock", methods=["POST"])
@role_required("Vendor")
def update_stock(product_id: int):
    vendor_svc = current_app.extensions["services"]["vendor"]
    qty = request.form.get("stock_quantity", type=int, default=0)
    ok, msg = vendor_svc.update_stock(g.user["user_id"], product_id, qty)
    flash(msg, "success" if ok else "danger")
    return redirect(url_for("vendor.dashboard"))


@vendor_bp.route("/vendor/products/<int:product_id>/edit", methods=["POST"])
@role_required("Vendor")
def edit_product(product_id: int):
    vendor_svc = current_app.extensions["services"]["vendor"]
    ok, msg = vendor_svc.update_product(g.user["user_id"], product_id, request.form.to_dict())
    flash(msg, "success" if ok else "danger")
    return redirect(url_for("vendor.dashboard"))


@vendor_bp.route("/vendor/products/<int:product_id>/delete", methods=["POST"])
@role_required("Vendor")
def delete_product(product_id: int):
    vendor_svc = current_app.extensions["services"]["vendor"]
    ok, msg = vendor_svc.delete_product(g.user["user_id"], product_id)
    flash(msg, "info" if ok else "danger")
    return redirect(url_for("vendor.dashboard"))


@vendor_bp.route("/vendor/orders/<int:order_id>/<action>", methods=["POST"])
@role_required("Vendor")
def order_action(order_id: int, action: str):
    vendor_svc = current_app.extensions["services"]["vendor"]
    ok, msg = vendor_svc.update_order_status(
        g.user["user_id"], order_id, action, request.form.get("reason", "")
    )
    flash(msg, "success" if ok else "danger")
    return redirect(url_for("vendor.dashboard"))


# ---------------- MODULE 7: DELIVERY PORTAL ----------------
@delivery_bp.route("/delivery")
@role_required("DeliveryAgent")
def dashboard():
    del_svc = current_app.extensions["services"]["delivery"]
    data = del_svc.get_agent_dashboard(g.user["user_id"])
    return render_template("delivery/dashboard.html", data=data)


@delivery_bp.route("/delivery/toggle-availability", methods=["POST"])
@role_required("DeliveryAgent")
def toggle_availability():
    del_svc = current_app.extensions["services"]["delivery"]
    avail = del_svc.toggle_availability(g.user["user_id"])
    flash(f"Availability set to {'Available' if avail else 'Offline'}.", "info")
    return redirect(url_for("delivery.dashboard"))


@delivery_bp.route("/delivery/<int:delivery_id>/status", methods=["POST"])
@role_required("DeliveryAgent")
def update_status(delivery_id: int):
    del_svc = current_app.extensions["services"]["delivery"]
    status = request.form.get("status", "")
    lat = request.form.get("latitude", type=float)
    lng = request.form.get("longitude", type=float)
    notes = request.form.get("notes", "")
    ok, msg = del_svc.update_delivery_status(g.user["user_id"], delivery_id, status, lat, lng, notes)
    flash(msg, "success" if ok else "danger")
    return redirect(url_for("delivery.dashboard"))


# ---------------- MODULE 8: ADMIN & SUPPORT ----------------
@admin_bp.route("/admin")
@role_required("Administrator")
def dashboard():
    admin_svc = current_app.extensions["services"]["admin_support"]
    data = admin_svc.get_admin_overview()
    report_type = request.args.get("report", "sales")
    report = admin_svc.generate_report(report_type)
    return render_template("admin/dashboard.html", data=data, report=report, active_report=report_type)


@admin_bp.route("/admin/reports/export/<report_type>")
@role_required("Administrator")
def export_report(report_type: str):
    admin_svc = current_app.extensions["services"]["admin_support"]
    report = admin_svc.generate_report(report_type)
    return Response(
        report["csv"],
        mimetype="text/csv",
        headers={"Content-Disposition": f"attachment; filename=freshcart_{report_type}_report.csv"},
    )


@admin_bp.route("/admin/users/<int:user_id>/status", methods=["POST"])
@role_required("Administrator")
def user_status(user_id: int):
    admin_svc = current_app.extensions["services"]["admin_support"]
    ok, msg = admin_svc.update_user_status(g.user["user_id"], user_id, request.form.get("status", "Active"))
    flash(msg, "success" if ok else "danger")
    return redirect(url_for("admin.dashboard"))


@admin_bp.route("/admin/vendors/<int:vendor_id>/toggle", methods=["POST"])
@role_required("Administrator")
def toggle_vendor(vendor_id: int):
    admin_svc = current_app.extensions["services"]["admin_support"]
    ok, msg = admin_svc.toggle_vendor_active(g.user["user_id"], vendor_id)
    flash(msg, "success" if ok else "danger")
    return redirect(url_for("admin.dashboard"))


@admin_bp.route("/admin/categories/add", methods=["POST"])
@role_required("Administrator")
def add_category():
    admin_svc = current_app.extensions["services"]["admin_support"]
    ok, msg = admin_svc.create_category(
        g.user["user_id"], request.form.get("name_en", ""), request.form.get("name_ar", "")
    )
    flash(msg, "success" if ok else "danger")
    return redirect(url_for("admin.dashboard"))


@admin_bp.route("/admin/dispatch/assign", methods=["POST"])
@role_required("Administrator")
def assign_delivery():
    admin_svc = current_app.extensions["services"]["admin_support"]
    order_id = request.form.get("order_id", type=int, default=0)
    agent_id = request.form.get("agent_id", type=int, default=0)
    ok, msg = admin_svc.assign_delivery(g.user["user_id"], order_id, agent_id)
    flash(msg, "success" if ok else "danger")
    return redirect(url_for("admin.dashboard"))


@admin_bp.route("/admin/promotions/add", methods=["POST"])
@role_required("Administrator")
def add_promotion():
    admin_svc = current_app.extensions["services"]["admin_support"]
    max_disc = request.form.get("max_discount_amount", type=float)
    ok, msg = admin_svc.create_promotion(
        admin_id=g.user["user_id"],
        code=request.form.get("code", ""),
        discount_type=request.form.get("discount_type", "PERCENTAGE"),
        discount_value=request.form.get("discount_value", type=float, default=0.0),
        min_order_amount=request.form.get("min_order_amount", type=float, default=0.0),
        max_discount_amount=max_disc,
        start_date=request.form.get("start_date", ""),
        end_date=request.form.get("end_date", ""),
        usage_limit=request.form.get("usage_limit", type=int, default=100),
    )
    flash(msg, "success" if ok else "danger")
    return redirect(url_for("admin.dashboard"))


@admin_bp.route("/admin/tickets/<int:ticket_id>/respond", methods=["POST"])
@role_required("Administrator")
def respond_ticket(ticket_id: int):
    admin_svc = current_app.extensions["services"]["admin_support"]
    ok, msg = admin_svc.respond_to_ticket(
        g.user["user_id"],
        ticket_id,
        request.form.get("response_text", ""),
        request.form.get("status", "InProgress"),
    )
    flash(msg, "success" if ok else "danger")
    return redirect(url_for("admin.dashboard"))


@support_bp.route("/support", methods=["GET", "POST"])
@login_required
def tickets():
    svcs = current_app.extensions["services"]
    admin_svc = svcs["admin_support"]
    if request.method == "POST":
        order_id = request.form.get("order_id", type=int)
        ok, msg, _ = admin_svc.create_ticket(
            user_id=g.user["user_id"],
            ticket_type=request.form.get("ticket_type", "Inquiry"),
            issue_category=request.form.get("issue_category", "General"),
            subject=request.form.get("subject", ""),
            description=request.form.get("description", ""),
            order_id=order_id if order_id else None,
            priority=request.form.get("priority", "Medium"),
        )
        flash(msg, "success" if ok else "danger")
        return redirect(url_for("support.tickets"))

    my_tickets = admin_svc.list_user_tickets(g.user["user_id"])
    my_orders = svcs["orders"].list_customer_orders(g.user["user_id"]) if g.user["role"] == "Customer" else []
    return render_template("support/tickets.html", tickets=my_tickets, orders=my_orders)


@support_bp.route("/notifications")
@login_required
def notifications():
    admin_svc = current_app.extensions["services"]["admin_support"]
    items = admin_svc.list_notifications(g.user["user_id"])
    admin_svc.mark_notifications_read(g.user["user_id"])
    return render_template("support/notifications.html", notifications=items)
