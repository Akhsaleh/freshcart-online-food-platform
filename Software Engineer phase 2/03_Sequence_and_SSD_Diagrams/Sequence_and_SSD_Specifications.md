# Sequence & System Sequence Diagram Specifications
## FreshCart Online Food Shopping Platform (Phase 2)
**Standard:** UML 2.5 / ECU Lecture 7 & Tutorial 7 Aligned

---

## 1. System Sequence Diagrams (SSDs — Black-Box System Boundary)
SSDs treat the entire FreshCart platform as a single `:FreshCartSystem` lifeline interacting directly with primary human actors.

| Diagram | File | Scenario & Covered Requirements |
| :--- | :--- | :--- |
| `SSD1` | `SSD1_Register_Login_Verify.png` | Registration with Law 151 consent, OTP verification, Login, and `alt` branch for 5-attempt lockout (`FR-1`..`3`, `NFR-9`, `NFR-28`) |
| `SSD2` | `SSD2_Browse_Cart_Checkout.png` | Product search, Add to cart with calculated totals, Promo code validation, and Order placement (`FR-6`..`23`) |
| `SSD3` | `SSD3_Order_Fulfilment_Delivery.png` | Multi-actor handoff: Vendor accepts/readies $\to$ Admin assigns $\to$ Delivery Agent updates GPS & delivers (`FR-25`..`33`) |
| `SSD4` | `SSD4_Cancel_Order_Refund_Support.png` | Pre-dispatch cancellation (`alt` guard) vs Support Ticket submission & Admin resolution (`FR-24`, `FR-28`, `FR-40`, `FR-41`) |

---

## 2. Detailed Object Sequence Diagrams (SD1–SD6 — White-Box MVC + Patterns)
Detailed Sequence Diagrams trace exact controller, service, design-pattern, and database interactions implemented in `implementation/app/`.

| Diagram | File | Participating Objects & Patterns Demonstrated |
| :--- | :--- | :--- |
| `SD1` | `SD1_User_Auth_and_Lockout.png` | `AuthController` $\to$ `AuthService` $\to$ `DatabaseManager` (Singleton) $\to$ `AuditLogObserver` (`alt` success vs 5-attempt lockout) |
| `SD2` | `SD2_Checkout_Payment_Strategy_Observer.png` | `CheckoutController` $\to$ `CheckoutService` $\to$ `PaymentProcessorFactory` (Factory) $\to$ `PaymentStrategy` (Strategy) $\to$ `DatabaseManager` $\to$ `EventManager` (Observer) |
| `SD3` | `SD3_Order_Fulfilment_and_Delivery_Tracking.png` | Vendor, Admin, DeliveryAgent $\to$ `DeliveryService` $\to$ `DatabaseManager` $\to$ `EventManager` (COD auto-settlement on `Delivered`) |
| `SD4` | `SD4_Cancel_Order_and_Refund.png` | `OrdersController` $\to$ `OrderService` $\to$ `PaymentProcessorFactory` (`refund()`) $\to$ `DatabaseManager` $\to$ `EventManager` |
| `SD5` | `SD5_Vendor_Stock_and_LowStock_Observer.png` | `VendorController` $\to$ `VendorService` $\to$ `EventManager` $\to$ `InventoryAlertObserver` (`alt` Out-of-Stock vs Low-Stock alert) |
| `SD6` | `SD6_Admin_Reports_and_Support_Ticket.png` | `AdminController` $\to$ `AdminSupportService` $\to$ `ReportGeneratorFactory` (Factory) $\to$ `ReportGenerator` $\to$ `DatabaseManager` |
