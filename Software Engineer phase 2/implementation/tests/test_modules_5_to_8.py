"""Tests for Modules 5-8 (Orders, Cancel/Refund, Vendor, Delivery, Admin Reports & Support)."""

from __future__ import annotations

from tests.conftest import login_as


def test_tc17_cancel_confirmed_online_order_issues_refund_and_restores_stock(app, client):
    """TC-17: Cancelling a Confirmed paid order restores inventory and issues Refund (FR-24, FR-28)."""
    login_as(client, "customer@freshcart.eg")
    # Place a paid order for 2 units of Product 1 (stock 48 -> 46)
    client.post("/cart/add", data={"product_id": 1, "quantity": 2}, follow_redirects=True)
    client.post(
        "/checkout",
        data={"address_id": 1, "slot_id": 1, "payment_method": "CreditCard", "card_last4": "4242"},
        follow_redirects=True,
    )
    db = app.extensions["db"]
    with db.get_connection() as conn:
        qty_after_order = conn.execute("SELECT stock_quantity FROM products WHERE product_id = 1").fetchone()[0]
        new_order_id = conn.execute("SELECT MAX(order_id) FROM orders").fetchone()[0]
    assert qty_after_order == 46

    cancel_resp = client.post(
        f"/orders/{new_order_id}/cancel",
        data={"reason": "Ordered wrong item"},
        follow_redirects=True,
    )
    assert b"cancelled" in cancel_resp.data
    assert b"Refunded" in cancel_resp.data

    with db.get_connection() as conn:
        qty_restored = conn.execute("SELECT stock_quantity FROM products WHERE product_id = 1").fetchone()[0]
        refund_cnt = conn.execute("SELECT COUNT(*) FROM refunds WHERE order_id = ?", (new_order_id,)).fetchone()[0]
    assert qty_restored == 48
    assert refund_cnt == 1


def test_tc18_cannot_cancel_dispatched_order(client):
    """TC-18: OutForDelivery seed order #2 cannot be cancelled directly (FR-28)."""
    login_as(client, "customer@freshcart.eg")
    resp = client.post("/orders/2/cancel", data={"reason": "Too late"}, follow_redirects=True)
    assert b"already been dispatched" in resp.data


def test_tc19_one_click_reorder_populates_cart(client):
    """TC-19: Customer 1-click reorders items from delivered order #1 (FR-27)."""
    login_as(client, "customer@freshcart.eg")
    resp = client.post("/orders/1/reorder", follow_redirects=True)
    assert b"Added all" in resp.data
    assert b"Fresh Farm Whole Milk" in resp.data


def test_tc20_vendor_stock_zero_and_low_stock_observer(app, client):
    """TC-20: Vendor stock=0 auto-marks Out of Stock (FR-34); low stock emits Observer alert (FR-35)."""
    login_as(client, "vendor@freshcart.eg")
    r_zero = client.post("/vendor/products/2/stock", data={"stock_quantity": 0}, follow_redirects=True)
    assert b"Out of Stock" in r_zero.data

    r_low = client.post("/vendor/products/2/stock", data={"stock_quantity": 3}, follow_redirects=True)
    assert b"updated to 3 units" in r_low.data

    db = app.extensions["db"]
    with db.get_connection() as conn:
        alerts = conn.execute(
            "SELECT notification_type FROM notifications WHERE user_id = 2 ORDER BY notification_id DESC LIMIT 2"
        ).fetchall()
    types = {a["notification_type"] for a in alerts}
    assert "LOW_STOCK_ALERT" in types
    assert "OUT_OF_STOCK_ALERT" in types


def test_tc21_vendor_create_product_and_order_fulfilment(app, client):
    """TC-21: Vendor creates product and moves Customer order Confirmed -> Preparing -> ReadyForPickup (FR-32, FR-33)."""
    login_as(client, "customer@freshcart.eg")
    client.post("/cart/add", data={"product_id": 1, "quantity": 1}, follow_redirects=True)
    client.post(
        "/checkout",
        data={"address_id": 1, "slot_id": 1, "payment_method": "CashOnDelivery"},
        follow_redirects=True,
    )
    db = app.extensions["db"]
    with db.get_connection() as conn:
        oid = conn.execute("SELECT MAX(order_id) FROM orders").fetchone()[0]

    client.get("/logout")
    login_as(client, "vendor@freshcart.eg")
    add_p = client.post(
        "/vendor/products/add",
        data={"name_en": "Organic Mint", "name_ar": "نعناع طازج", "category_id": 1, "price": 18.0, "stock_quantity": 25},
        follow_redirects=True,
    )
    assert b"Organic Mint" in add_p.data

    acc = client.post(f"/vendor/orders/{oid}/accept", follow_redirects=True)
    assert b"Preparing" in acc.data
    rdy = client.post(f"/vendor/orders/{oid}/ready", follow_redirects=True)
    assert b"ReadyForPickup" in rdy.data


def test_tc22_admin_assigns_delivery_and_agent_delivers_cod_order(app, client):
    """TC-22: Admin assigns ReadyForPickup order #3 and DeliveryAgent delivers COD order #2 settling payment (FR-29..31)."""
    login_as(client, "admin@freshcart.eg")
    assign = client.post("/admin/dispatch/assign", data={"order_id": 3, "agent_id": 4}, follow_redirects=True)
    assert b"Assigned order ORD-20261216-1003" in assign.data

    client.get("/logout")
    login_as(client, "driver@freshcart.eg")
    # Seed delivery #2 is OutForDelivery for COD order #2 -> mark Delivered
    del_resp = client.post(
        "/delivery/2/status",
        data={"status": "Delivered", "notes": "Handed over to Sara; cash collected"},
        follow_redirects=True,
    )
    assert b"marked as Delivered" in del_resp.data

    db = app.extensions["db"]
    with db.get_connection() as conn:
        o2 = conn.execute("SELECT status, payment_status FROM orders WHERE order_id = 2").fetchone()
    assert o2["status"] == "Delivered"
    assert o2["payment_status"] == "Paid"


def test_tc23_admin_reports_users_categories_promotions_and_support(app, client):
    """TC-23: Admin generates 4 report types + CSV, manages users/categories/promos, and resolves support tickets (FR-36..41)."""
    # Customer submits order issue ticket
    login_as(client, "customer@freshcart.eg")
    t_resp = client.post(
        "/support",
        data={
            "ticket_type": "OrderIssue",
            "issue_category": "MissingItem",
            "order_id": 1,
            "subject": "Missing receipt copy",
            "description": "Need stamped tax invoice copy.",
            "priority": "High",
        },
        follow_redirects=True,
    )
    assert b"Missing receipt copy" in t_resp.data

    client.get("/logout")
    login_as(client, "admin@freshcart.eg")
    for rt in ("sales", "orders", "revenue", "users"):
        r = client.get(f"/admin?report={rt}")
        assert r.status_code == 200
        csv_r = client.get(f"/admin/reports/export/{rt}")
        assert csv_r.status_code == 200 and b"," in csv_r.data

    # Category & Promo creation
    cat_r = client.post("/admin/categories/add", data={"name_en": "Organic Snacks", "name_ar": "سناكس عضوية"}, follow_redirects=True)
    assert b"Organic Snacks" in cat_r.data

    promo_r = client.post(
        "/admin/promotions/add",
        data={
            "code": "RAMADAN25",
            "discount_type": "PERCENTAGE",
            "discount_value": 25,
            "min_order_amount": 100,
            "start_date": "2026-01-01",
            "end_date": "2027-12-31",
            "usage_limit": 50,
        },
        follow_redirects=True,
    )
    assert b"RAMADAN25" in promo_r.data

    # Suspend & reactivate Omar (#6)
    susp = client.post("/admin/users/6/status", data={"status": "Suspended"}, follow_redirects=True)
    assert b"Suspended" in susp.data
    act = client.post("/admin/users/6/status", data={"status": "Active"}, follow_redirects=True)
    assert b"Active" in act.data

    # Reply to new ticket #2
    rep = client.post("/admin/tickets/2/respond", data={"response_text": "Invoice emailed!", "status": "Resolved"}, follow_redirects=True)
    assert b"updated to Resolved" in rep.data
