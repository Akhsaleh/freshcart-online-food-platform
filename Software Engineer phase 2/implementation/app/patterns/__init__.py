"""FreshCart Design Patterns Package (Singleton, Observer, Strategy, Factory Method)."""

from app.patterns.factory import (
    DiscountStrategyFactory,
    PaymentProcessorFactory,
    ReportGenerator,
    ReportGeneratorFactory,
)
from app.patterns.observer import (
    AuditLogObserver,
    EventManager,
    EventObserver,
    InventoryAlertObserver,
    NotificationObserver,
    build_default_event_manager,
)
from app.patterns.singleton import AppConfig, DatabaseManager
from app.patterns.strategy import (
    CashOnDeliveryStrategy,
    CreditCardPaymentStrategy,
    DebitCardPaymentStrategy,
    DigitalWalletPaymentStrategy,
    DiscountStrategy,
    FixedAmountDiscountStrategy,
    PaymentResult,
    PaymentStrategy,
    PercentageDiscountStrategy,
    RefundResult,
)

__all__ = [
    "AppConfig",
    "DatabaseManager",
    "EventObserver",
    "EventManager",
    "NotificationObserver",
    "AuditLogObserver",
    "InventoryAlertObserver",
    "build_default_event_manager",
    "PaymentResult",
    "RefundResult",
    "PaymentStrategy",
    "CreditCardPaymentStrategy",
    "DebitCardPaymentStrategy",
    "DigitalWalletPaymentStrategy",
    "CashOnDeliveryStrategy",
    "DiscountStrategy",
    "PercentageDiscountStrategy",
    "FixedAmountDiscountStrategy",
    "PaymentProcessorFactory",
    "DiscountStrategyFactory",
    "ReportGenerator",
    "ReportGeneratorFactory",
]
