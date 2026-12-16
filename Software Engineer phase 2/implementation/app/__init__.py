"""FreshCart Flask MVC Application Factory."""

from __future__ import annotations

import os
from datetime import datetime, timedelta
from typing import Any, Dict, Optional

from flask import Flask, flash, g, redirect, render_template, session, url_for

from app.controllers.auth_controller import auth_bp
from app.controllers.cart_checkout_controller import cart_bp, checkout_bp
from app.controllers.catalogue_controller import catalogue_bp
from app.controllers.helpers import TRANSLATIONS, get_csrf_token, validate_csrf
from app.controllers.operations_controller import admin_bp, delivery_bp, support_bp, vendor_bp
from app.controllers.orders_controller import orders_bp
from app.database.seed import seed_database
from app.patterns.observer import build_default_event_manager
from app.patterns.singleton import AppConfig, DatabaseManager
from app.services import (
    AdminSupportService,
    AuthService,
    CartService,
    CatalogueService,
    CheckoutService,
    DeliveryService,
    OrderService,
    VendorService,
)


def create_app(test_config: Optional[Dict[str, Any]] = None) -> Flask:
    app = Flask(
        __name__,
        template_folder=os.path.join(os.path.dirname(__file__), "templates"),
        static_folder=os.path.join(os.path.dirname(__file__), "static"),
    )
    app.config["SECRET_KEY"] = os.environ.get("FRESHCART_SECRET", "freshcart-ecu-se-phase2-secret-key")
    app.config["WTF_CSRF_ENABLED"] = True

    if test_config:
        app.config.update(test_config)

    db_path = app.config.get("DATABASE_PATH")
    db = DatabaseManager.get_instance(db_path)
    db.initialize_schema()
    seed_database(db, static_img_dir=os.path.join(app.static_folder, "img", "products"))

    events = build_default_event_manager()
    auth_svc = AuthService(db, events)
    catalogue_svc = CatalogueService(db)
    cart_svc = CartService(db)
    checkout_svc = CheckoutService(db, events, cart_svc)
    order_svc = OrderService(db, events, cart_svc)
    vendor_svc = VendorService(db, events)
    delivery_svc = DeliveryService(db, events)
    admin_support_svc = AdminSupportService(db, events)

    app.extensions["db"] = db
    app.extensions["events"] = events
    app.extensions["services"] = {
        "auth": auth_svc,
        "catalogue": catalogue_svc,
        "cart": cart_svc,
        "checkout": checkout_svc,
        "orders": order_svc,
        "vendor": vendor_svc,
        "delivery": delivery_svc,
        "admin_support": admin_support_svc,
    }

    @app.before_request
    def load_user_and_security_guards():
        validate_csrf()
        g.user = None
        g.cart_count = 0
        g.unread_notifications = 0

        # Session 30-min inactivity timeout check (NFR-10)
        cfg = AppConfig.get_instance()
        uid = session.get("user_id")
        if uid:
            last_act = session.get("last_activity")
            if last_act:
                try:
                    dt = datetime.fromisoformat(last_act)
                    if datetime.now() - dt > timedelta(minutes=cfg.session_timeout_minutes):
                        lang = session.get("lang", "en")
                        session.clear()
                        session["lang"] = lang
                        flash("Your session expired after 30 minutes of inactivity. Please sign in again.", "warning")
                        return redirect(url_for("auth.login"))
                except ValueError:
                    pass
            user = auth_svc.get_user_by_id(uid)
            if user and user["status"] == "Active":
                g.user = user
                session["last_activity"] = datetime.now().isoformat()
                if user["role"] == "Customer":
                    g.cart_count = cart_svc.get_cart_summary(uid)["item_count"]
                conn = db.get_connection()
                try:
                    g.unread_notifications = conn.execute(
                        "SELECT COUNT(*) FROM notifications WHERE user_id = ? AND is_read = 0", (uid,)
                    ).fetchone()[0]
                finally:
                    conn.close()
            else:
                session.pop("user_id", None)

    @app.context_processor
    def inject_globals():
        lang = session.get("lang", "en")
        if lang not in ("en", "ar"):
            lang = "en"
        return {
            "lang": lang,
            "is_rtl": lang == "ar",
            "t": TRANSLATIONS[lang],
            "csrf_token": get_csrf_token,
            "app_config": AppConfig.get_instance(),
        }

    @app.errorhandler(403)
    def forbidden(_err):
        return render_template("error.html", code=403, title="Access Denied (RBAC)", message="Your current role does not have permission to access this resource."), 403

    @app.errorhandler(404)
    def not_found(_err):
        return render_template("error.html", code=404, title="Page Not Found", message="The requested page does not exist."), 404

    app.register_blueprint(auth_bp)
    app.register_blueprint(catalogue_bp)
    app.register_blueprint(cart_bp)
    app.register_blueprint(checkout_bp)
    app.register_blueprint(orders_bp)
    app.register_blueprint(vendor_bp)
    app.register_blueprint(delivery_bp)
    app.register_blueprint(admin_bp)
    app.register_blueprint(support_bp)

    return app
