"""Module 1 Controller: Authentication, OTP Verification, Profile & Addresses."""

from __future__ import annotations

from datetime import datetime

from flask import Blueprint, current_app, flash, g, redirect, render_template, request, session, url_for

from app.controllers.helpers import login_required

auth_bp = Blueprint("auth", __name__)


@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        auth_svc = current_app.extensions["services"]["auth"]
        ok, msg, data = auth_svc.register_user(
            full_name=request.form.get("full_name", ""),
            email=request.form.get("email", ""),
            phone=request.form.get("phone", ""),
            password=request.form.get("password", ""),
            consent_accepted=bool(request.form.get("consent")),
            role=request.form.get("role", "Customer"),
            store_name=request.form.get("store_name", ""),
            vehicle_type=request.form.get("vehicle_type", "Motorcycle"),
            preferred_language=session.get("lang", "en"),
        )
        if ok and data:
            session["pending_verify_email"] = data["email"]
            session["dev_otp_hint"] = data["dev_otp"]
            flash(msg, "info")
            return redirect(url_for("auth.verify"))
        flash(msg, "danger")
    return render_template("auth/register.html")


@auth_bp.route("/verify", methods=["GET", "POST"])
def verify():
    auth_svc = current_app.extensions["services"]["auth"]
    email = request.values.get("email") or session.get("pending_verify_email", "")
    if request.method == "POST":
        action = request.form.get("action", "verify")
        if action == "resend":
            ok, msg, otp = auth_svc.resend_otp(email, purpose="REGISTRATION_VERIFY")
            if ok and otp:
                session["dev_otp_hint"] = otp
                flash(msg, "info")
            else:
                flash(msg, "danger")
            return redirect(url_for("auth.verify", email=email))

        ok, msg = auth_svc.verify_otp(email, request.form.get("otp_code", ""))
        if ok:
            session.pop("dev_otp_hint", None)
            session.pop("pending_verify_email", None)
            flash(msg, "success")
            return redirect(url_for("auth.login"))
        flash(msg, "danger")
    return render_template("auth/verify.html", email=email, dev_otp=session.get("dev_otp_hint"))


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        auth_svc = current_app.extensions["services"]["auth"]
        identifier = request.form.get("identifier", "")
        password = request.form.get("password", "")
        ok, msg, user = auth_svc.login(identifier, password)
        if ok and user:
            session["user_id"] = user["user_id"]
            session["role"] = user["role"]
            session["lang"] = user.get("preferred_language", "en")
            session["last_activity"] = datetime.now().isoformat()
            flash(msg, "success")
            next_url = request.args.get("next") or request.form.get("next")
            if next_url and next_url.startswith("/"):
                return redirect(next_url)
            if user["role"] == "Vendor":
                return redirect(url_for("vendor.dashboard"))
            if user["role"] == "DeliveryAgent":
                return redirect(url_for("delivery.dashboard"))
            if user["role"] == "Administrator":
                return redirect(url_for("admin.dashboard"))
            return redirect(url_for("catalogue.home"))
        flash(msg, "danger")
    return render_template("auth/login.html")


@auth_bp.route("/demo-login/<role>")
def demo_login(role: str):
    """Convenient one-click demo login button for TA/instructor demonstration."""
    demo_map = {
        "customer": "customer@freshcart.eg",
        "vendor": "vendor@freshcart.eg",
        "driver": "driver@freshcart.eg",
        "admin": "admin@freshcart.eg",
    }
    email = demo_map.get(role.lower())
    if not email:
        flash("Unknown demo role.", "danger")
        return redirect(url_for("auth.login"))
    auth_svc = current_app.extensions["services"]["auth"]
    ok, msg, user = auth_svc.login(email, "Password123!")
    if ok and user:
        session["user_id"] = user["user_id"]
        session["role"] = user["role"]
        session["lang"] = user.get("preferred_language", "en")
        session["last_activity"] = datetime.now().isoformat()
        flash(f"Signed in as demo {user['role']}: {user['full_name']}", "success")
        if user["role"] == "Vendor":
            return redirect(url_for("vendor.dashboard"))
        if user["role"] == "DeliveryAgent":
            return redirect(url_for("delivery.dashboard"))
        if user["role"] == "Administrator":
            return redirect(url_for("admin.dashboard"))
        return redirect(url_for("catalogue.home"))
    flash(msg, "danger")
    return redirect(url_for("auth.login"))


@auth_bp.route("/logout")
def logout():
    lang = session.get("lang", "en")
    session.clear()
    session["lang"] = lang
    flash("You have been signed out securely.", "info")
    return redirect(url_for("catalogue.home"))


@auth_bp.route("/forgot-password", methods=["GET", "POST"])
def forgot_password():
    auth_svc = current_app.extensions["services"]["auth"]
    if request.method == "POST":
        step = request.form.get("step", "request")
        email = request.form.get("email", "")
        if step == "request":
            ok, msg, otp = auth_svc.request_password_reset(email)
            if ok and otp:
                session["reset_email"] = email
                session["reset_otp_hint"] = otp
                flash(msg, "info")
            else:
                flash(msg, "danger")
            return redirect(url_for("auth.forgot_password"))
        ok, msg = auth_svc.reset_password(email, request.form.get("otp_code", ""), request.form.get("new_password", ""))
        if ok:
            session.pop("reset_email", None)
            session.pop("reset_otp_hint", None)
            flash(msg, "success")
            return redirect(url_for("auth.login"))
        flash(msg, "danger")
    return render_template(
        "auth/forgot_password.html",
        reset_email=session.get("reset_email", ""),
        dev_otp=session.get("reset_otp_hint"),
    )


@auth_bp.route("/profile", methods=["GET", "POST"])
@login_required
def profile():
    auth_svc = current_app.extensions["services"]["auth"]
    if request.method == "POST":
        action = request.form.get("action")
        if action == "update_profile":
            ok, msg = auth_svc.update_profile(
                g.user["user_id"],
                request.form.get("full_name", ""),
                request.form.get("phone", ""),
                request.form.get("preferred_language", "en"),
            )
            if ok:
                session["lang"] = request.form.get("preferred_language", "en")
            flash(msg, "success" if ok else "danger")
        elif action == "add_address":
            auth_svc.add_address(
                user_id=g.user["user_id"],
                label=request.form.get("label", "Home"),
                street=request.form.get("street", ""),
                city=request.form.get("city", ""),
                building_no=request.form.get("building_no", ""),
                floor_no=request.form.get("floor_no", ""),
                apartment_no=request.form.get("apartment_no", ""),
                is_default=bool(request.form.get("is_default")),
            )
            flash("Delivery address saved.", "success")
        elif action == "delete_address":
            ok, msg = auth_svc.delete_address(g.user["user_id"], int(request.form.get("address_id", 0)))
            flash(msg, "success" if ok else "danger")
        return redirect(url_for("auth.profile"))

    addresses = auth_svc.list_addresses(g.user["user_id"])
    return render_template("auth/profile.html", addresses=addresses)


@auth_bp.route("/language/<lang>")
def switch_language(lang: str):
    if lang in ("en", "ar"):
        session["lang"] = lang
        if g.user:
            current_app.extensions["services"]["auth"].set_language(g.user["user_id"], lang)
    return redirect(request.referrer or url_for("catalogue.home"))
