"""Tests for Design Patterns & Modules 1-4 (Auth, Catalogue, Cart, Checkout)."""

from __future__ import annotations

from datetime import datetime, timedelta

from app.patterns.factory import DiscountStrategyFactory, PaymentProcessorFactory, ReportGeneratorFactory
from app.patterns.observer import EventManager, EventObserver
from app.patterns.singleton import AppConfig, DatabaseManager
from app.patterns.strategy import FixedAmountDiscountStrategy, PercentageDiscountStrategy
from tests.conftest import login_as


class _SpyObserver(EventObserver):
    def __init__(self):
        self.events = []

    def update(self, event_type, payload):
        self.events.append((event_type, payload))


def test_tc01_singleton_identity():
    """TC-01: Verify DatabaseManager & AppConfig return identical Singleton instances."""
    assert DatabaseManager.get_instance() is DatabaseManager.get_instance()
    assert AppConfig.get_instance() is AppConfig.get_instance()


def test_tc02_register_missing_consent_rejected(client):
    """TC-02: Registration without Egypt Law 151/2020 consent fails validation."""
    resp = client.post(
        "/register",
        data={
            "full_name": "Nadia Ali",
            "email": "nadia@example.com",
            "phone": "+201112223344",
            "password": "Password123!",
        },
        follow_redirects=True,
    )
    assert b"consent is required" in resp.data


def test_tc03_register_and_otp_verification_flow(app, client):
    """TC-03: Register user, retrieve OTP, verify account, and sign in."""
    resp = client.post(
        "/register",
        data={
            "full_name": "Nadia Ali",
            "email": "nadia@example.com",
            "phone": "+201112223344",
            "password": "Password123!",
            "consent": "1",
        },
        follow_redirects=True,
    )
    assert b"Verify Account" in resp.data
    with client.session_transaction() as sess:
        otp = sess.get("dev_otp_hint")
    assert otp and len(otp) == 6

    vresp = client.post(
        "/verify",
        data={"email": "nadia@example.com", "otp_code": otp, "action": "verify"},
        follow_redirects=True,
    )
    assert b"Account verified successfully" in vresp.data

    lresp = login_as(client, "nadia@example.com")
    assert b"Welcome back, Nadia Ali!" in lresp.data


def test_tc04_duplicate_email_registration_blocked(client):
    """TC-04: Duplicate email registration returns clear error."""
    resp = client.post(
        "/register",
        data={
            "full_name": "Dup User",
            "email": "customer@freshcart.eg",
            "phone": "+201999999999",
            "password": "Password123!",
            "consent": "1",
        },
        follow_redirects=True,
    )
    assert b"already exists" in resp.data


def test_tc05_login_five_failed_attempts_locks_account(client):
    """TC-05: 5 consecutive failed login attempts lock account (NFR-9)."""
    for i in range(4):
        resp = client.post(
            "/login",
            data={"identifier": "customer@freshcart.eg", "password": "WrongPassword!"},
            follow_redirects=True,
        )
        assert b"remaining before temporary lockout" in resp.data

    lock_resp = client.post(
        "/login",
        data={"identifier": "customer@freshcart.eg", "password": "WrongPassword!"},
        follow_redirects=True,
    )
    assert b"temporarily locked after 5 consecutive failed login attempts" in lock_resp.data

    # Even valid password must be rejected while locked
    retry = login_as(client, "customer@freshcart.eg", "Password123!")
    assert b"Account temporarily locked" in retry.data


def test_tc06_password_reset_via_otp(client):
    """TC-06: Customer resets password via OTP and logs in with new credentials."""
    client.post(
        "/forgot-password",
        data={"step": "request", "email": "customer@freshcart.eg"},
        follow_redirects=True,
    )
    with client.session_transaction() as sess:
        otp = sess.get("reset_otp_hint")
    assert otp

    r2 = client.post(
        "/forgot-password",
        data={
            "step": "confirm",
            "email": "customer@freshcart.eg",
            "otp_code": otp,
            "new_password": "NewStrongPass99!",
        },
        follow_redirects=True,
    )
    assert b"Password reset successfully" in r2.data
    lresp = login_as(client, "customer@freshcart.eg", "NewStrongPass99!")
    assert b"Welcome back" in lresp.data


def test_tc07_session_30_min_inactivity_timeout(client):
    """TC-07: Session expires automatically after 30 minutes of inactivity (NFR-10)."""
    login_as(client, "customer@freshcart.eg")
    with client.session_transaction() as sess:
        sess["last_activity"] = (datetime.now() - timedelta(minutes=35)).isoformat()
    resp = client.get("/orders", follow_redirects=True)
    assert b"expired after 30 minutes" in resp.data


def test_tc08_rbac_prevents_customer_accessing_admin_and_vendor(client):
    """TC-08: RBAC returns HTTP 403 when Customer attempts Admin or Vendor endpoints (NFR-8)."""
    login_as(client, "customer@freshcart.eg")
    assert client.get("/admin").status_code == 403
    assert client.get("/vendor").status_code == 403
    assert client.get("/delivery").status_code == 403


def test_tc09_catalogue_search_filter_sort_and_allergens(client):
    """TC-09: Search, price filter, sort, and inspect product safety attributes (FR-6..9, NFR-29)."""
    r1 = client.get("/products?q=Tomatoes")
    assert b"Organic Vine Tomatoes" in r1.data

    r2 = client.get("/products?category_id=2&in_stock=1&sort=price_asc")
    assert b"Fresh Farm Whole Milk" in r2.data

    r3 = client.get("/products/3")
    assert b"Contains: Dairy (Lactose)" in r3.data
    assert b"Nutrition Facts" in r3.data


def test_tc10_bilingual_rtl_language_switch(client):
    """TC-10: Language switcher toggles Arabic RTL layout (NFR-17)."""
    resp = client.get("/language/ar", follow_redirects=True)
    assert b'dir="rtl"' in resp.data
    assert "فريش كارت".encode("utf-8") in resp.data
    resp_en = client.get("/language/en", follow_redirects=True)
    assert b'dir="ltr"' in resp_en.data


def test_tc11_verified_purchase_review_submission(app, client):
    """TC-11: Customer can submit a rating/review on a delivered product (FR-10)."""
    login_as(client, "customer@freshcart.eg")
    # Product 12 (Olive Oil) was in delivered seed order #1 and not yet reviewed
    resp = client.post(
        "/products/12",
        data={"rating": "5", "comment": "Authentic cold-pressed Sinai olive oil!"},
        follow_redirects=True,
    )
    assert b"verified review has been published" in resp.data
    assert b"Authentic cold-pressed Sinai olive oil!" in resp.data


def test_tc12_cart_add_out_of_stock_blocked(client):
    """TC-12: Adding an Out-of-Stock product (#7 Croissant, qty=0) is blocked (FR-11, FR-34)."""
    login_as(client, "customer@freshcart.eg")
    resp = client.post("/cart/add", data={"product_id": 7, "quantity": 1}, follow_redirects=True)
    assert b"Out of Stock" in resp.data


def test_tc13_cart_quantity_boundary_and_persistence(client):
    """TC-13: BVA quantity check above available stock & persistent DB cart calculation (FR-11..14)."""
    login_as(client, "customer@freshcart.eg")
    # Product 4 (Eggs) has stock 3: trying 4 fails BVA
    bad = client.post("/cart/add", data={"product_id": 4, "quantity": 4}, follow_redirects=True)
    assert b"Only 3 unit(s)" in bad.data

    # Add 2 units of Product 1 (35.00 EGP each = 70.00 subtotal)
    client.post("/cart/add", data={"product_id": 1, "quantity": 2}, follow_redirects=True)
    cart_page = client.get("/cart")
    assert b"Organic Vine Tomatoes" in cart_page.data
    assert b"70.00" in cart_page.data


def test_tc14_strategy_and_factory_patterns_unit():
    """TC-14: Verify Payment & Discount Strategy + Factory Method classes."""
    cc = PaymentProcessorFactory.create("CreditCard")
    ok_res = cc.pay(120.0, {"card_last4": "4242"})
    assert ok_res.success and ok_res.payment_status == "Paid"

    fail_res = cc.pay(120.0, {"card_last4": "0000"})
    assert not fail_res.success and fail_res.payment_status == "Failed"

    pct = DiscountStrategyFactory.create("PERCENTAGE")
    assert isinstance(pct, PercentageDiscountStrategy)
    assert pct.calculate_discount(500.0, 20.0, max_discount=80.0) == 80.0

    fixed = DiscountStrategyFactory.create("FIXED")
    assert isinstance(fixed, FixedAmountDiscountStrategy)
    assert fixed.calculate_discount(300.0, 50.0) == 50.0

    assert len(ReportGeneratorFactory.available_types()) == 4


def test_tc15_observer_pattern_broadcast():
    """TC-15: Verify EventManager Observer pattern notifies subscribed listeners."""
    mgr = EventManager()
    spy = _SpyObserver()
    mgr.subscribe("ORDER_PLACED", spy)
    mgr.notify("ORDER_PLACED", {"order_id": 99})
    assert len(spy.events) == 1
    assert spy.events[0][0] == "ORDER_PLACED"


def test_tc16_checkout_promo_card_decline_and_success_invoice(app, client):
    """TC-16: Promo code validation, card decline recovery, successful card checkout & invoice (FR-15..23)."""
    login_as(client, "customer@freshcart.eg")
    # Add 3x Tomatoes (35 * 3 = 105 EGP) to exceed min_order_amount=100 for WELCOME10
    client.post("/cart/add", data={"product_id": 1, "quantity": 3}, follow_redirects=True)

    # Expired promo rejected
    exp = client.post("/checkout", data={"action": "apply_promo", "promo_code": "EXPIRED5"}, follow_redirects=True)
    assert b"expired" in exp.data

    # Valid promo WELCOME10 applied
    good_promo = client.post("/checkout", data={"action": "apply_promo", "promo_code": "WELCOME10"}, follow_redirects=True)
    assert b"WELCOME10 applied" in good_promo.data

    # Card ending in 0000 declines gracefully without clearing cart
    decline = client.post(
        "/checkout",
        data={
            "address_id": 1,
            "slot_id": 1,
            "payment_method": "CreditCard",
            "card_last4": "0000",
            "promo_code": "WELCOME10",
        },
        follow_redirects=True,
    )
    assert b"Card authorization declined" in decline.data

    # Valid card succeeds and generates invoice
    ok_resp = client.post(
        "/checkout",
        data={
            "address_id": 1,
            "slot_id": 1,
            "payment_method": "CreditCard",
            "card_last4": "4242",
            "promo_code": "WELCOME10",
        },
        follow_redirects=True,
    )
    assert b"confirmed!" in ok_resp.data
    assert b"Real-Time Fulfillment" in ok_resp.data

    # Check invoice route works
    inv_resp = client.get("/orders/4/invoice")
    assert b"FreshCart Electronic Tax Invoice" in inv_resp.data
