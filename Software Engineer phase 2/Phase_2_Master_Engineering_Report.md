# Phase 2 Master Engineering Report & Rubric Compliance Matrix
## FreshCart — Online Food Shopping Platform
**Course:** Software Engineering I | **Phase:** Phase 2 Final Deliverables | **Date:** December 2026

---

## 1. Complete Phase 2 Grading Rubric Checklist
Every mandatory AND bonus rubric requirement has been completed, verified, and stored inside `Project/Software Engineer phase 2/`:

| Rubric Item | Status | Primary Deliverable(s) |
| :--- | :---: | :--- |
| **IEEE SRS (Official Template) + Jira Required** | Done | `01_SRS_and_Jira/Software_Requirements_Specification_IEEE_v2.docx`, `Jira_Backlog_Import.csv`, `Jira_Scrum_Board_Overview.png`, `Jira_Project_Plan_and_Board.md` |
| **Phase 1 Fixes: FRs, NFRs, UCs, ADs, 24-Table ERD, Updated Class Diagrams** | Done | `02_Updated_Phase1_Diagrams/` (`UC0`–`UC7`, `AD1`–`AD12`, `CD1_Updated`, `CD2_Updated`, `ERD_Relational_Schema_v2.png`, `schema_postgres.sql`, `schema_sqlite.sql`, `Use_Case_Specifications_v2.md`) |
| **Sequence Diagrams (incl. System Sequence Diagrams - SSDs)** | Done | `03_Sequence_and_SSD_Diagrams/` (`SSD1`–`SSD4` + `SD1`–`SD6` + `Sequence_and_SSD_Specifications.md`) |
| **System Architecture & Applied Architectural Patterns** | Done | `04_System_Architecture/` (`ARCH1`–`ARCH3` + `System_Architecture_Specification.md`: 4-Tier Layered, MVC, Client-Server, Pub-Sub) |
| **Implementation Class Diagram with MVC Pattern** | Done | `05_MVC_Implementation_Class_Diagram_and_Patterns/` (`MVC_CD1`, `MVC_CD2`, `MVC_Implementation_Class_Specifications.md`) |
| **Front End Design for All Functions (HTML5, Bootstrap 5.3)** | Done | `implementation/app/templates/` & `07_Frontend_Design_Screenshots/` (17 Desktop, Mobile & Arabic RTL screenshots + guide) |
| **Working Implementation (>= 5 Modules Worked & Tested)** | Done | **8 Working Modules** in `implementation/` (Auth, Catalogue, Cart, Checkout, Orders, Vendor, Delivery, Admin & Support) |
| **Test Cases Table + Manual Execution + Recorded Video** | Done | `08_Testing_and_Demo_Video/` (`Test_Plan_and_Test_Cases.docx`, `test_execution_results.txt` 36/36 passed, `Manual_Test_Execution_Demo.mp4`) |
| **BONUS 1: Apply 2+ Design Patterns (Discussed)** | Done | **4 Design Patterns** in `implementation/app/patterns/` (`Singleton`, `Observer`, `Strategy`, `Factory Method`) + `Design_Patterns_Documentation.md` + `DP_Applied_Design_Patterns.png` |
| **BONUS 2: Well-Written Docs & Additional UML Diagrams (Object & Communication)** | Done | `06_Additional_UML_Diagrams_Bonus/` (`OBJ1`, `OBJ2`, `COMM1`, `COMM2`, `COMM3` + specs) |
| **BONUS 3: GitHub Usage** | Done | Local Git repo initialized with feature branches (`feat/architecture-and-uml`, `feat/core-mvc-and-patterns`, `feat/frontend-responsive-rtl`, `feat/testing-and-docs`) + `.github/workflows/ci.yml` + Issue/PR templates |
| **BONUS 4: Responsive Design (Mobile & Desktop Compatibility)** | Done | Bootstrap 5.3 grid + mobile sticky bottom nav + Arabic RTL (`14_mobile_home.png`..`17_mobile_order_tracking.png`) |
| **BONUS 5: Professional Project Poster Design (Print-Ready)** | Done | `09_Project_Poster_Bonus/` (`Project_Poster_Print_Ready.pdf` A1 Print-Ready + `Project_Poster_Preview.png` + `poster_source.html`) |

---

## 2. Phase 1 Gaps Identified & Resolved in Phase 2
1. **SRS Template Alignment:** Phase 1 SRS missed official `SRS_template-ieee.docx` sections (`Revision History`, `1.2 Conventions`, `1.3 Audience`, `2.4 Operating Env`, `2.6 User Docs`, `4.x Stimulus/Response`, `5.2 Safety`, `5.4 Quality`, `5.5 Business Rules`, `Appendices A–C`). Fixed in `Software_Requirements_Specification_IEEE_v2.docx`.
2. **Use Case Descriptions:** Expanded from 5 (`UC-DESC-01`–`05`) to **10 full descriptions** (`UC-DESC-01`–`10`) in `Use_Case_Specifications_v2.md`.
3. **Activity Diagram Gap (`FR-36/37`):** Added **`AD12_Admin_Manage_Users_Categories_Vendors.png`**.
4. **ERD Completeness:** Phase 1 `ERD_Relational_Schema.png` showed only 17 of 24 tables. Replaced with **`ERD_Relational_Schema_v2.png`** displaying **all 24 tables in 3NF**.
5. **Class Diagrams:** Added missing `ProductImage`, `TicketResponse`, `AuditLog`, and `Report` in `CD1_Updated` and `CD2_Updated`.

---

## 3. Implemented & Tested Modules (8 Modules — Rubric Requires >= 5)
1. **Module 1 — Account & Authentication (`auth_bp` / `AuthService`)**: Registration with Egypt Law 151 consent, 6-digit OTP verification, `bcrypt` hashing, RBAC, 5-attempt lockout, 30-min timeout, OTP password reset, bilingual profile & address book.
2. **Module 2 — Product Catalogue & Reviews (`catalogue_bp` / `CatalogueService`)**: Category browsing, EN/AR search, brand/price/rating/stock filters & sorting, nutrition/allergens/expiry disclosure, verified-purchase 1–5 star reviews.
3. **Module 3 — Persistent Shopping Cart (`cart_bp` / `CartService`)**: Cross-session DB carts, stock boundary guards, automatic subtotal, 14% VAT, free-delivery threshold (`>= 400 EGP`).
4. **Module 4 — Checkout, Promotions & Payments (`checkout_bp` / `CheckoutService`)**: Address selection, capacity-checked time slots, `DiscountStrategy` promo codes, `PaymentProcessorFactory` (Card/Wallet/COD), atomic Order + Electronic Invoice.
5. **Module 5 — Order Tracking, Reorder & Refunds (`orders_bp` / `OrderService`)**: Order history, 5-step live tracking stepper, courier details & ETA, 1-click reorder, pre-dispatch cancellation with stock restore & automated refund.
6. **Module 6 — Vendor Hub & Inventory Alerts (`vendor_bp` / `VendorService`)**: Product CRUD, automatic Out-of-Stock flag at `qty=0`, `InventoryAlertObserver` low-stock notifications, order Accept/Ready/Reject.
7. **Module 7 — Delivery Logistics & Courier Portal (`delivery_bp` / `DeliveryService`)**: Availability toggle, assigned deliveries queue, status & GPS/ETA updates, automatic COD settlement on delivery.
8. **Module 8 — Platform Administration & Support (`admin_bp`, `support_bp` / `AdminSupportService`)**: User status management, categories & vendor governance, delivery dispatch, promotions CRUD, `ReportGeneratorFactory` (`sales`, `orders`, `revenue`, `users` + CSV export), support tickets & audit logs.

---

## 4. End-to-End Traceability Summary (`FR-1`..`FR-41` & `NFR-1`..`NFR-30`)
| Requirement Group | Phase 1 / Updated UML | Phase 2 Sequence / MVC / Patterns | Implemented Files | Verified Test Case(s) |
| :--- | :--- | :--- | :--- | :--- |
| `FR-1`..`FR-5`, `NFR-6/8/9/10/28/30` | `UC1`, `AD1`, `AD2`, `CD1_Updated` | `SSD1`, `SD1`, `MVC_CD1`, `Singleton`, `Observer` | `auth_controller.py`, `auth_service.py` | `TC-01`..`TC-08`, `TC-24`, `TC-35` |
| `FR-6`..`FR-10`, `NFR-1/2/17/29` | `UC2`, `AD3`, `CD1_Updated` | `SSD2`, `MVC_CD1` | `catalogue_controller.py`, `catalogue_service.py` | `TC-09`..`TC-11`, `TC-33`, `TC-36` |
| `FR-11`..`FR-14` | `UC2`, `AD4`, `CD1_Updated` | `SSD2`, `MVC_CD1` | `cart_checkout_controller.py`, `cart_service.py` | `TC-12`, `TC-13`, `TC-25`, `TC-26` |
| `FR-15`..`FR-23`, `NFR-4/7/15` | `UC3`, `AD5`, `CD2_Updated` | `SSD2`, `SD2`, `COMM1`, `OBJ1`, `Strategy`, `Factory` | `cart_checkout_controller.py`, `checkout_service.py`, `strategy.py`, `factory.py` | `TC-14`, `TC-16`, `TC-27`, `TC-28` |
| `FR-24`..`FR-28`, `FR-31` | `UC4`, `AD6`, `AD7`, `CD2_Updated` | `SSD3`, `SSD4`, `SD4`, `COMM3`, `OBJ2` | `orders_controller.py`, `order_service.py` | `TC-17`..`TC-19`, `TC-34` |
| `FR-32`..`FR-35` | `UC5`, `AD8`, `CD1_Updated` | `SD5`, `MVC_CD2`, `Observer` | `operations_controller.py`, `vendor_service.py`, `observer.py` | `TC-15`, `TC-20`, `TC-21`, `TC-29`, `TC-30` |
| `FR-29`..`FR-31` | `UC6`, `AD6`, `CD2_Updated` | `SSD3`, `SD3`, `COMM2`, `OBJ2` | `operations_controller.py`, `delivery_service.py` | `TC-22`, `TC-31`, `TC-32` |
| `FR-36`..`FR-41`, `NFR-27` | `UC7`, `AD9`..`AD12`, `CD2_Updated` | `SSD4`, `SD6`, `MVC_CD2`, `Factory` | `operations_controller.py`, `admin_support_service.py`, `factory.py` | `TC-23`, `TC-34`, `TC-36` |
