# TA Discussion & Live Demo Guide
## FreshCart Online Food Shopping Platform (Phase 2)

---

## 1. Quick Start Commands (During TA Evaluation)
```powershell
cd "implementation"
python -m pytest -v          # Runs all 36 unit, integration & security tests
python run.py                # Starts app at http://127.0.0.1:5055
```

### Demo Role Accounts (Password for all: `Password123!`)
| Role | Email | One-Click Button on `/login` |
| :--- | :--- | :--- |
| **Customer** | `customer@freshcart.eg` | Customer |
| **Vendor** | `vendor@freshcart.eg` | Vendor |
| **Delivery Agent** | `driver@freshcart.eg` | Delivery Agent |
| **Administrator** | `admin@freshcart.eg` | Administrator |

### Active Promo Codes for Checkout Demo
- `WELCOME10` (10% off, min order 100 EGP) | `FRESH20` (20% off, max 80 EGP) | `SAVE50` (50 EGP fixed off, min 250 EGP) | `EXPIRED5` (Negative test)
- **Test Card Decline:** Enter `0000` in the Card Last 4 Digits field during checkout to demonstrate failure handling without losing cart items.

---

## 2. Anticipated TA Discussion Questions & Concise Answers

1. **Q: Which Architectural Patterns did you implement and why?**
   - **Layered Architecture (4 Tiers)** separates UI (`templates/`), Flask Controllers (`controllers/`), Business Services + Patterns (`services/`, `patterns/`), and Data Access (`DatabaseManager` + 24 SQLite/PostgreSQL tables), giving high functional cohesion and low coupling.
   - **MVC Pattern:** Blueprints (`controllers/`) handle routing/RBAC/CSRF, Services + Dataclasses (`models/`, `services/`) encapsulate state and business rules, and Jinja2 + Bootstrap 5.3 RTL/LTR templates (`templates/`) render views.
   - **Publish-Subscribe / Event-Driven:** `EventManager` decouples transactions from notifications, vendor stock alerts, and security audit logs.

2. **Q: Explain the 4 Design Patterns you implemented (Bonus).**
   - **Singleton (`patterns/singleton.py`):** `DatabaseManager` and `AppConfig` use thread-safe double-checked locking (`get_instance()`) so every module shares one database configuration and business rule source.
   - **Observer (`patterns/observer.py`):** `EventManager` notifies `NotificationObserver`, `AuditLogObserver`, and `InventoryAlertObserver` automatically on events like `ORDER_PLACED`, `ACCOUNT_LOCKED`, and `STOCK_UPDATED`.
   - **Strategy (`patterns/strategy.py`):** Interchangeable `PaymentStrategy` (`CreditCard`, `DebitCard`, `DigitalWallet`, `CashOnDelivery`) and `DiscountStrategy` (`Percentage`, `FixedAmount`) eliminate brittle `if/elif` trees.
   - **Factory Method (`patterns/factory.py`):** `PaymentProcessorFactory`, `DiscountStrategyFactory`, and `ReportGeneratorFactory` (`sales`, `orders`, `revenue`, `users`) encapsulate concrete object creation.

3. **Q: How is Security & PCI-DSS enforced?**
   - Passwords use salted `bcrypt` (`NFR-6`); 5 consecutive wrong logins lock the account for 15 min (`NFR-9`); idle sessions expire after 30 min (`NFR-10`); `@role_required` enforces RBAC (`NFR-8`); POST routes check CSRF tokens (`NFR-11`); SQL uses parameterized `?` placeholders; card numbers are never stored (`NFR-7`).

4. **Q: What is the difference between Sequence Diagrams and Communication Diagrams (Bonus)?**
   - Both model dynamic object interactions, but **Sequence Diagrams** emphasize **time ordering** (top-to-bottom lifelines & activation bars), whereas **Communication Diagrams** emphasize **structural object links** with nested decimal message numbers (`1:`, `1.1:`, `1.1.1:`).

5. **Q: What Phase 1 errors/gaps were fixed in Phase 2?**
   - Aligned SRS completely with `SRS_template-ieee.docx`; expanded formal Use Case descriptions from 5 to 10; added missing `AD12`; updated ERD from 17 to all 24 tables (`ERD_Relational_Schema_v2.png`); added `ProductImage`, `TicketResponse`, `AuditLog`, and `Report` to `CD1/CD2_Updated`.
