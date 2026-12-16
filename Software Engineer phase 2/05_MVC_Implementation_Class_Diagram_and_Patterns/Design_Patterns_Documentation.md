# Applied Design Patterns Documentation (Bonus Requirement)
## FreshCart Online Food Shopping Platform — Lecture 9 & GoF Template

We intentionally applied **4 textbook Design Patterns** (2 from ECU Lecture 9 + 2 classic GoF patterns) across `implementation/app/patterns/`.

---

## 1. Singleton Pattern (Creational — Lecture 9)
- **File:** `implementation/app/patterns/singleton.py` (`DatabaseManager`, `AppConfig`)
- **Context & Problem:** Multiple services and Flask controllers need consistent access to the SQLite/PostgreSQL connection manager and platform-wide business constants (14% VAT, 5-attempt lockout limit, 30-min timeout). Direct instantiation across modules would risk divergent configuration or orphaned database paths.
- **Solution:** Private `_instance` class attribute guarded by a `threading.Lock` (double-checked locking). `__new__` blocks direct instantiation (`RuntimeError`), forcing callers to use `DatabaseManager.get_instance()` and `AppConfig.get_instance()`.
- **Consequences:** Single source of truth for schema lifecycle, ACID transactions, and security thresholds; includes `reset_instance()` strictly for isolated pytest runs.

---

## 2. Observer / Publish-Subscribe Pattern (Behavioral — Lecture 9)
- **File:** `implementation/app/patterns/observer.py` (`EventManager`, `EventObserver`, `NotificationObserver`, `AuditLogObserver`, `InventoryAlertObserver`)
- **Context & Problem:** Domain mutations (placing an order, account lockout, updating product stock, resolving a ticket) require notifying customers, alerting vendors on low stock, and writing security audit logs — without coupling `CheckoutService` or `VendorService` directly to notification/logging SQL tables.
- **Solution:** `EventManager` acts as the Subject maintaining a subscription registry (`subscribe`, `unsubscribe`, `notify`). Three concrete `EventObserver` classes listen independently:
  - `NotificationObserver` inserts SMS/Email/Push notifications (`FR-26`).
  - `AuditLogObserver` subscribes to `"*"` to record immutable audit trails (`NFR-27`).
  - `InventoryAlertObserver` subscribes to `"STOCK_UPDATED"` and automatically emits `OUT_OF_STOCK_ALERT` (`qty == 0`) or `LOW_STOCK_ALERT` (`0 < qty <= threshold`) (`FR-34`, `FR-35`).
- **Consequences:** High functional cohesion and loose coupling (Lecture 7); new notification channels (e.g., Webhook) can subscribe without editing existing services.

---

## 3. Strategy Pattern (Behavioral — GoF)
- **File:** `implementation/app/patterns/strategy.py` (`PaymentStrategy`, `DiscountStrategy`)
- **Context & Problem:** Checkout must support 4 payment methods (`CreditCard`, `DebitCard`, `DigitalWallet`, `CashOnDelivery`) and 2 promotional discount formulas (`PERCENTAGE` with cap, `FIXED` amount) without sprawling `if/elif` chains inside `CheckoutService`.
- **Solution:**
  - `PaymentStrategy` defines `pay(amount, metadata)` and `refund(tx_id, amount)`, implemented by `CreditCardPaymentStrategy`, `DebitCardPaymentStrategy`, `DigitalWalletPaymentStrategy`, and `CashOnDeliveryStrategy`.
  - `DiscountStrategy` defines `calculate_discount(subtotal, value, max_discount)`, implemented by `PercentageDiscountStrategy` and `FixedAmountDiscountStrategy`.
- **Consequences:** Open/Closed Principle compliance — adding Apple Pay or Buy-1-Get-1 promotions requires only a new Strategy subclass.

---

## 4. Factory Method Pattern (Creational — GoF)
- **File:** `implementation/app/patterns/factory.py` (`PaymentProcessorFactory`, `DiscountStrategyFactory`, `ReportGeneratorFactory`)
- **Context & Problem:** Controllers and services receive string parameters from forms/URLs (`payment_method="CreditCard"`, `report="sales"`) and must instantiate the right concrete strategy or report generator cleanly.
- **Solution:** Factory classes map string keys to concrete classes via clean registries (`_REGISTRY`, `_GENERATORS`) and raise explicit `ValueError` for unsupported types. `ReportGeneratorFactory` instantiates `SalesReportGenerator`, `OrderReportGenerator`, `RevenueReportGenerator`, or `UserActivityReportGenerator` (`FR-39`).
- **Consequences:** Decouples business orchestration from concrete class construction and simplifies unit testing.
