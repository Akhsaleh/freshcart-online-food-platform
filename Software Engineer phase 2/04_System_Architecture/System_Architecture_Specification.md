# System Architecture Specification
## FreshCart Online Food Shopping Platform (Phase 2)
**Aligned with:** Lecture 8 (Software Architectural Design & Patterns)

---

## 1. Architectural Overview & Diagrams
- `ARCH1_System_Layered_Architecture.png`: Full 4-Tier Layered, Client-Server & Event-Driven architecture with external gateway adapters.
- `ARCH2_MVC_Request_Lifecycle.png`: End-to-end Model-View-Controller + Observer execution trace per HTTP request.
- `ARCH3_Package_and_Deployment_Diagram.png`: UML Package Diagram (Lecture 7) illustrating modular coupling across `app.controllers`, `app.templates`, `app.services`, `app.patterns`, `app.models`, and `app.database`.

---

## 2. Applied Architectural Patterns & Styles (Lecture 8)

### 2.1 Layered (4-Tier) Architecture
1. **Presentation Tier:** Responsive HTML5 + Bootstrap 5.3 (LTR & Arabic RTL) rendered for Customers, Vendors, Delivery Agents, and Administrators.
2. **Controller & Security Tier:** Flask Blueprints (`auth_bp`, `catalogue_bp`, `cart_bp`, `checkout_bp`, `orders_bp`, `vendor_bp`, `delivery_bp`, `admin_bp`, `support_bp`) enforcing CSRF validation, 30-min session timeout, and RBAC (`@role_required`).
3. **Business Logic & Patterns Tier:** 8 single-responsibility Service classes orchestrating business rules alongside GoF patterns (`Strategy`, `Factory Method`, `Observer`, `Singleton`).
4. **Data Access & Persistence Tier:** `DatabaseManager` Singleton executing parameterized ACID SQL transactions against a 24-table 3NF schema.

### 2.2 Model-View-Controller (MVC) Pattern
- **Model:** Python domain dataclasses (`app/models/`) + SQLite/PostgreSQL tables + Services (`app/services/`).
- **View:** Auto-escaped Jinja2 templates (`app/templates/`) styled with Bootstrap 5.3 LTR/RTL CSS (`NFR-17`, `NFR-21`).
- **Controller:** Flask Blueprints (`app/controllers/`) validating requests, enforcing RBAC/CSRF, delegating to services, and selecting views or JSON responses.

### 2.3 Client-Server & Publish-Subscribe (Event-Driven) Styles
- **Client-Server:** Clean separation between browser/mobile clients, Flask HTTP server, and external PCI-DSS Payment / Notification / Map service boundaries.
- **Publish-Subscribe (Observer):** `EventManager` decouples core transactions from side-effect consumers (`NotificationObserver`, `AuditLogObserver`, `InventoryAlertObserver`), keeping module coupling low and cohesion functional (Lecture 7).

---

## 3. Architectural Mapping to Non-Functional Requirements (NFRs)
| NFR | Quality Attribute | Architectural Mechanism |
| :--- | :--- | :--- |
| **NFR-1, NFR-2** | Performance | Indexed 3NF queries (`idx_products_name_en`, `price`, `category_id`), lightweight SSR HTML + local static Bootstrap assets |
| **NFR-3, NFR-23** | Scalability | Stateless HTTP controllers; horizontal worker readiness; PostgreSQL-compatible DDL (`schema_postgres.sql`) |
| **NFR-6, NFR-8..11** | Security | Salted `bcrypt` password hashing, RBAC decorators, 5-attempt lockout, 30-min idle timeout, CSRF tokens, parameterized SQL, Jinja2 XSS auto-escaping |
| **NFR-7** | PCI-DSS Compliance | Tokenized `PaymentStrategy` abstraction — zero card PAN or CVV persisted |
| **NFR-15** | Data Integrity | Atomic `DatabaseManager.transaction()` context manager with automatic rollback on exception |
| **NFR-17, NFR-21** | Usability & RTL | Dynamic `<html dir="rtl" lang="ar">` + `bootstrap.rtl.min.css` switcher + mobile bottom navigation bar |
| **NFR-25, NFR-27** | Maintainability & Auditing | Modular 8-service package decomposition + immutable `AuditLogObserver` |
