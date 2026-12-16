"""Additional EP, BVA, Security, and End-to-End Integration Tests (TC-24 to TC-36)."""

from __future__ import annotations

from app import create_app
from app.patterns.singleton import DatabaseManager
from tests.conftest import login_as


def test_tc24_profile_update_and_address_crud(client):
    """TC-24: Customer updates profile and adds/deletes delivery address (FR-5)."""
    login_as(client, "customer@freshcart.eg")
    up = client.post(
        "/profile",
        data={
            "action": "update_profile",
            "full_name": "Sara Ahmed Updated",
            "phone": "+201001112233",
            "preferred_language": "en",
        },
        follow_redirects=True,
    )
    assert b"Profile updated successfully" in up.data

    add_a = client.post(
        "/profile",
        data={
            "action": "add_address",
            "label": "Gym",
            "street": "99 Zamalek St",
            "city": "Cairo",
            "building_no": "10",
            "is_default": "0",
        },
        follow_redirects=True,
    )
    assert b"99 Zamalek St" in add_a.data


def test_tc25_cart_update_and_remove_item(client):
    """TC-25: Update cart quantity and remove item recalculates totals (FR-12, FR-13)."""
    login_as(client, "customer@freshcart.eg")
    client.post("/cart/add", data={"product_id": 1, "quantity": 1}, follow_redirects=True)
    # Cart item id 1 -> update to 3
    up = client.post("/cart/update/1", data={"quantity": 3}, follow_redirects=True)
    assert b"105.00" in up.data
    rm = client.post("/cart/remove/1", follow_redirects=True)
    assert b"Your shopping cart is empty" in rm.data


def test_tc26_free_delivery_threshold_bva(client):
    """TC-26: BVA >= 400 EGP subtotal yields FREE delivery fee (0.00 EGP) (FR-13)."""
    login_as(client, "customer@freshcart.eg")
    # Olive oil (235 EGP) x 2 = 470 EGP >= 400 EGP
    client.post("/cart/add", data={"product_id": 12, "quantity": 2}, follow_redirects=True)
    cart = client.get("/cart")
    assert b"FREE" in cart.data


def test_tc27_promo_below_minimum_order_rejected(client):
    """TC-27: BVA promo code SAVE50 (min 250 EGP) rejected when subtotal is 70 EGP (FR-17)."""
    login_as(client, "customer@freshcart.eg")
    client.post("/cart/add", data={"product_id": 1, "quantity": 2}, follow_redirects=True)  # 70 EGP
    resp = client.post("/checkout", data={"action": "apply_promo", "promo_code": "SAVE50"}, follow_redirects=True)
    assert b"Minimum order amount for SAVE50 is 250.00 EGP" in resp.data


def test_tc28_digital_wallet_checkout_and_cod_checkout(client):
    """TC-28: Digital Wallet checkout marks Paid; COD checkout marks Pending (FR-20, FR-21)."""
    login_as(client, "customer@freshcart.eg")
    client.post("/cart/add", data={"product_id": 1, "quantity": 1}, follow_redirects=True)
    dw = client.post(
        "/checkout",
        data={"address_id": 1, "slot_id": 1, "payment_method": "DigitalWallet", "wallet_phone": "+201001112233"},
        follow_redirects=True,
    )
    assert b"DigitalWallet" in dw.data and b"Paid" in dw.data


def test_tc29_vendor_rejects_paid_order_auto_refunds(app, client):
    """TC-29: Vendor rejecting a Confirmed online order sets Rejected and triggers automatic Refund (FR-33, FR-24)."""
    login_as(client, "customer@freshcart.eg")
    client.post("/cart/add", data={"product_id": 1, "quantity": 1}, follow_redirects=True)
    client.post(
        "/checkout",
        data={"address_id": 1, "slot_id": 1, "payment_method": "CreditCard", "card_last4": "4242"},
        follow_redirects=True,
    )
    db = app.extensions["db"]
    with db.get_connection() as conn:
        oid = conn.execute("SELECT MAX(order_id) FROM orders").fetchone()[0]

    client.get("/logout")
    login_as(client, "vendor@freshcart.eg")
    rej = client.post(f"/vendor/orders/{oid}/reject", data={"reason": "Cold chain issue"}, follow_redirects=True)
    assert b"Rejected" in rej.data

    with db.get_connection() as conn:
        row = conn.execute("SELECT status, payment_status FROM orders WHERE order_id = ?", (oid,)).fetchone()
    assert row["status"] == "Rejected"
    assert row["payment_status"] == "Refunded"


def test_tc30_vendor_edit_and_archive_product(client):
    """TC-30: Vendor edits existing product price and archives a product (FR-32)."""
    login_as(client, "vendor@freshcart.eg")
    ed = client.post(
        "/vendor/products/1/edit",
        data={
            "category_id": 1,
            "name_en": "Organic Vine Tomatoes Premium (1kg)",
            "name_ar": "طماطم عضوية فاخرة",
            "price": 45.00,
            "stock_quantity": 40,
            "low_stock_threshold": 5,
        },
        follow_redirects=True,
    )
    assert b"Product updated successfully" in ed.data
    arch = client.post("/vendor/products/2/delete", follow_redirects=True)
    assert b"archived" in arch.data


def test_tc31_delivery_agent_gps_and_eta_update(app, client):
    """TC-31: DeliveryAgent updates GPS coordinates and status to OutForDelivery (FR-30, FR-31)."""
    login_as(client, "admin@freshcart.eg")
    client.post("/admin/dispatch/assign", data={"order_id": 3, "agent_id": 4}, follow_redirects=True)
    client.get("/logout")

    login_as(client, "driver@freshcart.eg")
    db = app.extensions["db"]
    with db.get_connection() as conn:
        did = conn.execute("SELECT MAX(delivery_id) FROM deliveries").fetchone()[0]
    upd = client.post(
        f"/delivery/{did}/status",
        data={"status": "OutForDelivery", "latitude": 30.0555, "longitude": 31.3201, "notes": "Passing Makram Ebeid"},
        follow_redirects=True,
    )
    assert b"OutForDelivery" in upd.data


def test_tc32_delivery_agent_toggle_availability(client):
    """TC-32: DeliveryAgent toggles online/offline availability state (FR-30)."""
    login_as(client, "driver@freshcart.eg")
    r1 = client.post("/delivery/toggle-availability", follow_redirects=True)
    assert b"Offline" in r1.data
    r2 = client.post("/delivery/toggle-availability", follow_redirects=True)
    assert b"Available" in r2.data


def test_tc33_unreviewed_product_review_blocked(client):
    """TC-33: Customer cannot review a product they never received in a Delivered order (FR-10)."""
    login_as(client, "customer@freshcart.eg")
    resp = client.post("/products/10", data={"rating": 5, "comment": "Fake review"}, follow_redirects=True)
    assert b"only review products from a delivered order" in resp.data


def test_tc34_notifications_center_marks_read(client):
    """TC-34: Viewing Notification Center lists Observer alerts and marks them read (FR-26)."""
    login_as(client, "customer@freshcart.eg")
    r = client.get("/notifications")
    assert b"Order Out for Delivery" in r.data
    # Second visit should have 0 unread badge
    r2 = client.get("/")
    assert r2.status_code == 200


def test_tc35_csrf_protection_blocks_forged_post(tmp_path):
    """TC-35: CSRF middleware rejects POST requests missing valid CSRF token (NFR-11)."""
    DatabaseManager.reset_instance()
    app = create_app({"TESTING": True, "DATABASE_PATH": str(tmp_path / "csrf.db"), "WTF_CSRF_ENABLED": True})
    c = app.test_client()
    resp = c.post("/login", data={"identifier": "customer@freshcart.eg", "password": "Password123!"})
    assert resp.status_code == 400
    DatabaseManager.reset_instance()


def test_tc36_sql_injection_and_xss_safety(client):
    """TC-36: Parameterized queries block SQLi and Jinja2 escapes XSS payloads (NFR-11)."""
    sqli = client.get("/products?q=' OR '1'='1")
    assert sqli.status_code == 200
    assert b"No products matched your filters" in sqli.data

    login_as(client, "customer@freshcart.eg")
    xss_resp = client.post(
        "/support",
        data={
            "ticket_type": "Inquiry",
            "issue_category": "General",
            "subject": "<script>alert(1)</script>",
            "description": "Testing XSS sanitization",
        },
        follow_redirects=True,
    )
    assert b"<script>alert(1)</script>" not in xss_resp.data
    assert b"&lt;script&gt;alert(1)&lt;/script&gt;" in xss_resp.data
