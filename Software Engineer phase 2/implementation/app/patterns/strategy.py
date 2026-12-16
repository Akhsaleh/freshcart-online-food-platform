"""Strategy Design Pattern (Behavioral - GoF).

Provides interchangeable algorithms for:
1. PaymentStrategy: CreditCard, DebitCard, DigitalWallet, CashOnDelivery (FR-20..24, NFR-7)
2. DiscountStrategy: PercentageDiscount, FixedAmountDiscount (FR-17, FR-38)
"""

from __future__ import annotations

import uuid
from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Any, Dict, Optional


@dataclass(frozen=True)
class PaymentResult:
    success: bool
    payment_status: str  # 'Paid' | 'Pending' | 'Failed'
    gateway_name: str
    transaction_id: Optional[str]
    response_code: str
    message: str


@dataclass(frozen=True)
class RefundResult:
    success: bool
    refund_status: str  # 'Completed' | 'Failed'
    gateway_refund_id: Optional[str]
    message: str


class PaymentStrategy(ABC):
    """Strategy interface encapsulating payment authorization & refund reversal."""

    @abstractmethod
    def pay(self, amount: float, metadata: Dict[str, Any]) -> PaymentResult:
        """Process a payment of `amount` EGP."""

    @abstractmethod
    def refund(self, transaction_id: str, amount: float) -> RefundResult:
        """Process a monetary refund for an earlier transaction."""


class CreditCardPaymentStrategy(PaymentStrategy):
    """PCI-DSS tokenized Credit Card gateway simulation (no PAN/CVV persisted)."""

    def pay(self, amount: float, metadata: Dict[str, Any]) -> PaymentResult:
        card_last4 = str(metadata.get("card_last4", "")).strip()
        # Deterministic decline trigger for manual & automated negative testing
        if card_last4 == "0000" or metadata.get("simulate_decline"):
            return PaymentResult(
                success=False,
                payment_status="Failed",
                gateway_name="PaymobSandbox-PCI",
                transaction_id=None,
                response_code="DECLINED_402",
                message="Card authorization declined by issuer (Test card ending in 0000).",
            )
        tx_id = f"TX-CC-{uuid.uuid4().hex[:10].upper()}"
        return PaymentResult(
            success=True,
            payment_status="Paid",
            gateway_name="PaymobSandbox-PCI",
            transaction_id=tx_id,
            response_code="APPROVED_00",
            message=f"Credit Card charged {amount:.2f} EGP via tokenized gateway.",
        )

    def refund(self, transaction_id: str, amount: float) -> RefundResult:
        ref_id = f"REF-CC-{uuid.uuid4().hex[:10].upper()}"
        return RefundResult(
            success=True,
            refund_status="Completed",
            gateway_refund_id=ref_id,
            message=f"Refunded {amount:.2f} EGP to original credit card ({transaction_id}).",
        )


class DebitCardPaymentStrategy(PaymentStrategy):
    """PCI-DSS tokenized Debit Card (Meeza / Visa Debit) gateway simulation."""

    def pay(self, amount: float, metadata: Dict[str, Any]) -> PaymentResult:
        card_last4 = str(metadata.get("card_last4", "")).strip()
        if card_last4 == "0000" or metadata.get("simulate_decline"):
            return PaymentResult(
                success=False,
                payment_status="Failed",
                gateway_name="MeezaDebitGateway",
                transaction_id=None,
                response_code="INSUFFICIENT_FUNDS",
                message="Debit Card payment declined.",
            )
        tx_id = f"TX-DC-{uuid.uuid4().hex[:10].upper()}"
        return PaymentResult(
            success=True,
            payment_status="Paid",
            gateway_name="MeezaDebitGateway",
            transaction_id=tx_id,
            response_code="APPROVED_00",
            message=f"Debit Card charged {amount:.2f} EGP.",
        )

    def refund(self, transaction_id: str, amount: float) -> RefundResult:
        ref_id = f"REF-DC-{uuid.uuid4().hex[:10].upper()}"
        return RefundResult(
            success=True,
            refund_status="Completed",
            gateway_refund_id=ref_id,
            message=f"Refunded {amount:.2f} EGP to debit card ({transaction_id}).",
        )


class DigitalWalletPaymentStrategy(PaymentStrategy):
    """Mobile / Digital Wallet payment simulation (Vodafone Cash / InstaPay)."""

    def pay(self, amount: float, metadata: Dict[str, Any]) -> PaymentResult:
        wallet_phone = str(metadata.get("wallet_phone", "")).strip()
        if wallet_phone.endswith("0000"):
            return PaymentResult(
                success=False,
                payment_status="Failed",
                gateway_name="InstaPayWalletGW",
                transaction_id=None,
                response_code="WALLET_TIMEOUT",
                message="Digital wallet authorization rejected or timed out.",
            )
        tx_id = f"TX-DW-{uuid.uuid4().hex[:10].upper()}"
        return PaymentResult(
            success=True,
            payment_status="Paid",
            gateway_name="InstaPayWalletGW",
            transaction_id=tx_id,
            response_code="WALLET_OK",
            message=f"Digital Wallet charged {amount:.2f} EGP.",
        )

    def refund(self, transaction_id: str, amount: float) -> RefundResult:
        ref_id = f"REF-DW-{uuid.uuid4().hex[:10].upper()}"
        return RefundResult(
            success=True,
            refund_status="Completed",
            gateway_refund_id=ref_id,
            message=f"Refunded {amount:.2f} EGP to digital wallet ({transaction_id}).",
        )


class CashOnDeliveryStrategy(PaymentStrategy):
    """Cash on Delivery strategy: confirms order immediately with Pending settlement."""

    def pay(self, amount: float, metadata: Dict[str, Any]) -> PaymentResult:
        tx_id = f"COD-{uuid.uuid4().hex[:10].upper()}"
        return PaymentResult(
            success=True,
            payment_status="Pending",
            gateway_name="CashOnDelivery",
            transaction_id=tx_id,
            response_code="COD_SCHEDULED",
            message=f"Cash on Delivery scheduled for {amount:.2f} EGP upon handover.",
        )

    def refund(self, transaction_id: str, amount: float) -> RefundResult:
        return RefundResult(
            success=True,
            refund_status="Completed",
            gateway_refund_id="COD-NO-REFUND",
            message="COD order cancelled prior to cash collection; no monetary refund required.",
        )


class DiscountStrategy(ABC):
    """Strategy interface for promotion/coupon calculation (FR-17, FR-38)."""

    @abstractmethod
    def calculate_discount(
        self, subtotal: float, discount_value: float, max_discount: Optional[float] = None
    ) -> float:
        """Return EGP discount amount rounded to 2 decimal places."""


class PercentageDiscountStrategy(DiscountStrategy):
    def calculate_discount(
        self, subtotal: float, discount_value: float, max_discount: Optional[float] = None
    ) -> float:
        raw = subtotal * (discount_value / 100.0)
        if max_discount is not None and max_discount > 0:
            raw = min(raw, float(max_discount))
        return round(min(raw, subtotal), 2)


class FixedAmountDiscountStrategy(DiscountStrategy):
    def calculate_discount(
        self, subtotal: float, discount_value: float, max_discount: Optional[float] = None
    ) -> float:
        return round(min(float(discount_value), subtotal), 2)
