"""Module 1: Account & Authentication Service (FR-1..5, NFR-6, NFR-8..10, NFR-28, NFR-30)."""

from __future__ import annotations

import hashlib
import random
from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional, Tuple

import bcrypt

from app.patterns.observer import EventManager
from app.patterns.singleton import AppConfig, DatabaseManager


class AuthService:
    """Handles registration, OTP verification, login lockout, password reset, and profile/addresses."""

    def __init__(self, db: DatabaseManager, events: EventManager) -> None:
        self.db = db
        self.events = events
        self.config = AppConfig.get_instance()

    @staticmethod
    def hash_password(raw_password: str) -> str:
        return bcrypt.hashpw(raw_password.encode("utf-8"), bcrypt.gensalt(rounds=10)).decode("utf-8")

    @staticmethod
    def verify_password(raw_password: str, hashed: str) -> bool:
        try:
            return bcrypt.checkpw(raw_password.encode("utf-8"), hashed.encode("utf-8"))
        except Exception:
            return False

    @staticmethod
    def _hash_otp(otp: str) -> str:
        return hashlib.sha256(otp.encode("utf-8")).hexdigest()

    def register_user(
        self,
        full_name: str,
        email: str,
        phone: str,
        password: str,
        consent_accepted: bool,
        role: str = "Customer",
        store_name: str = "",
        vehicle_type: str = "Motorcycle",
        preferred_language: str = "en",
    ) -> Tuple[bool, str, Optional[Dict[str, Any]]]:
        email = email.strip().lower()
        phone = phone.strip()
        full_name = full_name.strip()

        if not full_name or not email or not phone or len(password) < 8:
            return False, "Please provide full name, valid email, phone, and a password of at least 8 characters.", None
        if not consent_accepted:
            return False, "Explicit data protection consent is required (Egypt Law No. 151/2020).", None
        if role not in ("Customer", "Vendor", "DeliveryAgent"):
            role = "Customer"

        with self.db.transaction() as conn:
            dup = conn.execute(
                "SELECT user_id FROM users WHERE email = ? OR phone = ?", (email, phone)
            ).fetchone()
            if dup:
                return False, "An account with this email or phone number already exists.", None

            pwd_hash = self.hash_password(password)
            cur = conn.execute(
                """
                INSERT INTO users (full_name, email, phone, password_hash, role, preferred_language, status, is_verified)
                VALUES (?, ?, ?, ?, ?, ?, 'Pending', 0)
                """,
                (full_name, email, phone, pwd_hash, role, preferred_language if preferred_language in ("en", "ar") else "en"),
            )
            user_id = cur.lastrowid

            if role == "Customer":
                conn.execute("INSERT INTO customers (customer_id) VALUES (?)", (user_id,))
                conn.execute("INSERT INTO shopping_carts (user_id) VALUES (?)", (user_id,))
            elif role == "Vendor":
                conn.execute(
                    "INSERT INTO vendors (vendor_id, store_name) VALUES (?, ?)",
                    (user_id, store_name.strip() or f"{full_name}'s Store"),
                )
            elif role == "DeliveryAgent":
                conn.execute(
                    "INSERT INTO delivery_agents (agent_id, vehicle_type) VALUES (?, ?)",
                    (user_id, vehicle_type if vehicle_type in ("Motorcycle", "Bicycle", "Car", "Van") else "Motorcycle"),
                )

            otp_code = f"{random.randint(100000, 999999)}"
            expires_at = (datetime.now() + timedelta(minutes=self.config.otp_expiry_minutes)).isoformat()
            conn.execute(
                """
                INSERT INTO verification_codes (user_id, code_hash, channel, purpose, expires_at)
                VALUES (?, ?, 'Email', 'REGISTRATION_VERIFY', ?)
                """,
                (user_id, self._hash_otp(otp_code), expires_at),
            )

        self.events.notify(
            "USER_REGISTERED",
            {
                "actor_id": user_id,
                "entity_name": "users",
                "entity_id": user_id,
                "details": f"Registered new {role} account ({email}), pending OTP verification.",
            },
        )
        return True, "Account created. Please enter the 6-digit verification OTP.", {
            "user_id": user_id,
            "email": email,
            "dev_otp": otp_code,
        }

    def verify_otp(self, email: str, otp_code: str, purpose: str = "REGISTRATION_VERIFY") -> Tuple[bool, str]:
        email = email.strip().lower()
        now_iso = datetime.now().isoformat()
        with self.db.transaction() as conn:
            user = conn.execute("SELECT user_id FROM users WHERE email = ?", (email,)).fetchone()
            if not user:
                return False, "Account not found."
            code_row = conn.execute(
                """
                SELECT code_id, code_hash, expires_at, used_at
                FROM verification_codes
                WHERE user_id = ? AND purpose = ? AND used_at IS NULL
                ORDER BY code_id DESC LIMIT 1
                """,
                (user["user_id"], purpose),
            ).fetchone()
            if not code_row:
                return False, "No active verification code found. Please request a new code."
            if code_row["expires_at"] < now_iso:
                return False, "Verification code has expired. Please resend a new code."
            if code_row["code_hash"] != self._hash_otp(otp_code.strip()):
                return False, "Invalid verification code. Please check and retry."

            conn.execute("UPDATE verification_codes SET used_at = ? WHERE code_id = ?", (now_iso, code_row["code_id"]))
            if purpose == "REGISTRATION_VERIFY":
                conn.execute(
                    "UPDATE users SET is_verified = 1, status = 'Active', updated_at = CURRENT_TIMESTAMP WHERE user_id = ?",
                    (user["user_id"],),
                )
        self.events.notify(
            "USER_VERIFIED",
            {"actor_id": user["user_id"], "entity_name": "users", "entity_id": user["user_id"], "details": f"Verified {purpose} for {email}."},
        )
        return True, "Account verified successfully. You may now log in."

    def resend_otp(self, email: str, purpose: str = "REGISTRATION_VERIFY") -> Tuple[bool, str, Optional[str]]:
        email = email.strip().lower()
        otp_code = f"{random.randint(100000, 999999)}"
        expires_at = (datetime.now() + timedelta(minutes=self.config.otp_expiry_minutes)).isoformat()
        with self.db.transaction() as conn:
            user = conn.execute("SELECT user_id FROM users WHERE email = ?", (email,)).fetchone()
            if not user:
                return False, "No account found for that email.", None
            conn.execute(
                """
                INSERT INTO verification_codes (user_id, code_hash, channel, purpose, expires_at)
                VALUES (?, ?, 'Email', ?, ?)
                """,
                (user["user_id"], self._hash_otp(otp_code), purpose, expires_at),
            )
        return True, "A new verification code has been dispatched.", otp_code

    def request_password_reset(self, email: str) -> Tuple[bool, str, Optional[str]]:
        return self.resend_otp(email, purpose="PASSWORD_RESET")

    def reset_password(self, email: str, otp_code: str, new_password: str) -> Tuple[bool, str]:
        if len(new_password) < 8:
            return False, "New password must be at least 8 characters long."
        ok, msg = self.verify_otp(email, otp_code, purpose="PASSWORD_RESET")
        if not ok:
            return False, msg
        pwd_hash = self.hash_password(new_password)
        with self.db.transaction() as conn:
            conn.execute(
                """
                UPDATE users
                SET password_hash = ?, failed_login_attempts = 0, locked_until = NULL, updated_at = CURRENT_TIMESTAMP
                WHERE email = ?
                """,
                (pwd_hash, email.strip().lower()),
            )
        return True, "Password reset successfully. You can now sign in with your new password."

    def login(self, identifier: str, password: str) -> Tuple[bool, str, Optional[Dict[str, Any]]]:
        ident = identifier.strip().lower()
        now = datetime.now()
        now_iso = now.isoformat()

        with self.db.transaction() as conn:
            user = conn.execute(
                "SELECT * FROM users WHERE LOWER(email) = ? OR phone = ?",
                (ident, identifier.strip()),
            ).fetchone()
            if not user:
                return False, "Invalid email/phone or password.", None
            if user["status"] == "Deleted":
                return False, "This account has been deleted.", None
            if user["status"] == "Suspended":
                return False, "Your account is currently suspended. Contact support.", None
            if user["locked_until"] and user["locked_until"] > now_iso:
                return False, "Account temporarily locked due to 5 failed login attempts. Try again later.", None
            if not user["is_verified"]:
                return False, "Account is not verified yet. Please verify with your OTP first.", None

            if not self.verify_password(password, user["password_hash"]):
                attempts = int(user["failed_login_attempts"]) + 1
                locked_until = None
                if attempts >= self.config.max_failed_login_attempts:
                    locked_until = (now + timedelta(minutes=self.config.lockout_minutes)).isoformat()
                conn.execute(
                    "UPDATE users SET failed_login_attempts = ?, locked_until = ? WHERE user_id = ?",
                    (attempts, locked_until, user["user_id"]),
                )
                uid = user["user_id"]
                locked_evt = bool(locked_until)
            else:
                conn.execute(
                    "UPDATE users SET failed_login_attempts = 0, locked_until = NULL WHERE user_id = ?",
                    (user["user_id"],),
                )
                user_dict = dict(user)
                locked_evt = False

        if not locals().get("user_dict"):
            if locked_evt:
                self.events.notify(
                    "ACCOUNT_LOCKED",
                    {
                        "actor_id": uid,
                        "entity_name": "users",
                        "entity_id": uid,
                        "details": f"Account locked for {self.config.lockout_minutes} min after {attempts} failed logins (NFR-9).",
                    },
                )
                return False, "Account temporarily locked after 5 consecutive failed login attempts.", None
            remaining = self.config.max_failed_login_attempts - attempts
            return False, f"Invalid credentials. {remaining} attempt(s) remaining before temporary lockout.", None

        self.events.notify(
            "USER_LOGIN",
            {"actor_id": user_dict["user_id"], "entity_name": "users", "entity_id": user_dict["user_id"], "details": f"Logged in ({user_dict['role']})."},
        )
        return True, f"Welcome back, {user_dict['full_name']}!", user_dict

    def get_user_by_id(self, user_id: int) -> Optional[Dict[str, Any]]:
        conn = self.db.get_connection()
        try:
            row = conn.execute("SELECT * FROM users WHERE user_id = ?", (user_id,)).fetchone()
            return dict(row) if row else None
        finally:
            conn.close()

    def update_profile(self, user_id: int, full_name: str, phone: str, preferred_language: str) -> Tuple[bool, str]:
        lang = preferred_language if preferred_language in ("en", "ar") else "en"
        with self.db.transaction() as conn:
            dup = conn.execute(
                "SELECT user_id FROM users WHERE phone = ? AND user_id != ?",
                (phone.strip(), user_id),
            ).fetchone()
            if dup:
                return False, "Phone number already in use by another account."
            conn.execute(
                "UPDATE users SET full_name = ?, phone = ?, preferred_language = ?, updated_at = CURRENT_TIMESTAMP WHERE user_id = ?",
                (full_name.strip(), phone.strip(), lang, user_id),
            )
        return True, "Profile updated successfully."

    def set_language(self, user_id: int, lang: str) -> None:
        if lang not in ("en", "ar"):
            return
        with self.db.transaction() as conn:
            conn.execute("UPDATE users SET preferred_language = ? WHERE user_id = ?", (lang, user_id))

    def list_addresses(self, user_id: int) -> List[Dict[str, Any]]:
        conn = self.db.get_connection()
        try:
            rows = conn.execute(
                "SELECT * FROM addresses WHERE user_id = ? ORDER BY is_default DESC, address_id DESC",
                (user_id,),
            ).fetchall()
            return [dict(r) for r in rows]
        finally:
            conn.close()

    def add_address(
        self,
        user_id: int,
        label: str,
        street: str,
        city: str,
        building_no: str = "",
        floor_no: str = "",
        apartment_no: str = "",
        is_default: bool = False,
    ) -> int:
        with self.db.transaction() as conn:
            if is_default:
                conn.execute("UPDATE addresses SET is_default = 0 WHERE user_id = ?", (user_id,))
            cur = conn.execute(
                """
                INSERT INTO addresses (user_id, label, street, building_no, floor_no, apartment_no, city, latitude, longitude, is_default)
                VALUES (?, ?, ?, ?, ?, ?, ?, 30.0444, 31.2357, ?)
                """,
                (user_id, label or "Home", street.strip(), building_no.strip(), floor_no.strip(), apartment_no.strip(), city.strip(), 1 if is_default else 0),
            )
            return int(cur.lastrowid)

    def delete_address(self, user_id: int, address_id: int) -> Tuple[bool, str]:
        with self.db.transaction() as conn:
            used = conn.execute("SELECT 1 FROM orders WHERE address_id = ? LIMIT 1", (address_id,)).fetchone()
            if used:
                return False, "Cannot delete an address linked to existing orders."
            conn.execute("DELETE FROM addresses WHERE address_id = ? AND user_id = ?", (address_id, user_id))
        return True, "Address removed."
