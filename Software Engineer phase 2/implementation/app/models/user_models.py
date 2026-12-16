"""Domain models for Users, Profiles, Addresses, and Verification Codes."""

from __future__ import annotations

from abc import ABC
from dataclasses import dataclass
from typing import Optional


@dataclass
class User(ABC):
    """Abstract base entity mirroring the UML `User` superclass."""

    user_id: Optional[int]
    full_name: str
    email: str
    phone: str
    password_hash: str
    role: str
    preferred_language: str = "en"
    status: str = "Active"
    is_verified: bool = False
    failed_login_attempts: int = 0
    locked_until: Optional[str] = None

    def is_locked(self, now_iso: str) -> bool:
        return bool(self.locked_until and self.locked_until > now_iso)


@dataclass
class Customer(User):
    consent_given_at: Optional[str] = None


@dataclass
class Vendor(User):
    store_name: str = ""
    store_description: str = ""
    store_logo_url: Optional[str] = None
    business_license_no: Optional[str] = None
    rating: float = 5.0
    is_active: bool = True


@dataclass
class DeliveryAgent(User):
    vehicle_type: str = "Motorcycle"
    license_plate: Optional[str] = None
    current_latitude: Optional[float] = None
    current_longitude: Optional[float] = None
    is_available: bool = True
    active_deliveries_count: int = 0


@dataclass
class Administrator(User):
    pass


@dataclass
class Address:
    address_id: Optional[int]
    user_id: int
    label: str
    street: str
    city: str
    building_no: Optional[str] = None
    floor_no: Optional[str] = None
    apartment_no: Optional[str] = None
    state: Optional[str] = None
    postal_code: Optional[str] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    is_default: bool = False


@dataclass
class VerificationCode:
    code_id: Optional[int]
    user_id: int
    code_hash: str
    channel: str
    purpose: str
    expires_at: str
    used_at: Optional[str] = None
