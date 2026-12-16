# Use Case Specifications (v2.0 — Phase 2 Updated)
## FreshCart Online Food Shopping Platform
**Standard:** UML 2.5 / IEEE 830 / Lecture 4 & Tutorial 3 Aligned  
**Phase 1 Gap Fixed:** Phase 1 included only 5 detailed use-case descriptions (`UC-DESC-01` to `05`). Phase 2 adds `UC-DESC-06` through `UC-DESC-10` so all major subsystems have formal IEEE use-case specifications matching the implemented platform.

---

## 1. Use Case Package Structure & Diagrams
All 8 Use Case Diagrams from Phase 1 are preserved and verified against the implemented system:
- `UC0_System_Overview.png` — Package-level System Boundary
- `UC1_Account_and_Authentication.png` — Registration, OTP Verification, Login, Lockout, Password Reset, Profile & Addresses
- `UC2_Product_Browsing_and_Cart.png` — Category Browsing, Bilingual Search, Multi-Filters, Nutrition/Allergens, Reviews & Persistent Cart
- `UC3_Checkout_and_Payment.png` — Checkout, Delivery Slots, Promo Codes, Strategy Payment, Electronic Invoice
- `UC4_Order_Management_and_Support.png` — Live Tracking, Courier Info/ETA, Order History, Reorder, Cancel/Refund, Support Tickets
- `UC5_Vendor_Management.png` — Product CRUD, Auto Out-of-Stock (`qty=0`), Low-Stock Alerts, Order Accept/Ready/Reject
- `UC6_Delivery_Management.png` — Courier Availability, Assigned Orders, GPS & Delivery Status Updates, COD Collection
- `UC7_Administration.png` — User Management, Category/Vendor Governance, Delivery Dispatch, Promotions, Analytical Reports, Ticket Resolution

---

## 2. Complete Formal Use Case Descriptions (`UC-DESC-01` to `UC-DESC-10`)

### UC-DESC-01: Place Order and Checkout (`FR-15` to `FR-23`, `NFR-7`, `NFR-15`)
- **Primary Actor:** Customer | **Secondary Actors:** Payment Gateway, Notification Service
- **Pre-conditions:** Customer is authenticated; cart has $\ge 1$ active in-stock item.
- **Main Success Scenario:**
  1. Customer opens Checkout (`/checkout`) and selects a saved delivery address (or enters a new inline address).
  2. Customer chooses an available delivery time slot with capacity (`current_orders < max_orders`).
  3. Customer optionally applies a promo code (`WELCOME10`, `FRESH20`, `SAVE50`); `DiscountStrategy` validates expiry, usage limit, and minimum order amount.
  4. System renders Order Summary (subtotal, discount, 14% VAT, delivery fee, grand total).
  5. Customer chooses payment method (`CreditCard`, `DebitCard`, `DigitalWallet`, `CashOnDelivery`) and clicks **Confirm & Place Order**.
  6. `PaymentProcessorFactory` instantiates the selected `PaymentStrategy`; online methods authorize via tokenized gateway.
  7. System executes atomic SQL transaction: creates Order (`ORD-YYYYMMDD-XXXX`), OrderItems, Payment, Electronic Invoice (`INV-YYYYMMDD-XXXX`), decrements product stock (auto-flagging `is_out_of_stock=1` at `0`), increments slot count, and clears cart.
  8. `EventManager` notifies `NotificationObserver`, `AuditLogObserver`, and `InventoryAlertObserver`.
- **Exceptions:** `2a.` Slot full $\to$ prompt selection; `3a.` Invalid/expired/below-min promo $\to$ display reason; `6a.` Card declined (`0000`) $\to$ display error and keep cart intact.

### UC-DESC-02: Register and Verify Account (`FR-1`, `FR-2`, `NFR-6`, `NFR-28`, `NFR-30`)
- **Primary Actor:** Visitor | **Secondary Actors:** Email/SMS Service
- **Main Success Scenario:**
  1. Visitor submits Full Name, Email, Phone, Password ($\ge 8$ chars), Role (`Customer`/`Vendor`/`DeliveryAgent`), and explicit Egypt Law 151/2020 consent checkbox.
  2. System checks uniqueness, hashes password with salted `bcrypt`, creates `Pending` user + role specialization row, and generates a 6-digit SHA-256-hashed OTP valid for 10 minutes.
  3. Visitor submits OTP on `/verify`; System activates account (`status='Active'`, `is_verified=1`).
- **Exceptions:** Missing consent $\to$ block submission; Duplicate email/phone $\to$ display error; Expired/wrong OTP $\to$ allow Resend OTP.

### UC-DESC-03: Browse, Search, Filter and View Products (`FR-6` to `FR-10`, `NFR-1`, `NFR-2`, `NFR-29`)
- **Primary Actor:** Customer / Visitor
- **Main Success Scenario:**
  1. User browses categories (`categories` table, EN/AR) or submits keyword search.
  2. User refines via brand, min/max price, minimum rating, in-stock-only toggle, and sort order (`price_asc`, `price_desc`, `rating`, `featured`).
  3. User selects a product (`/products/<id>`) to view price, stock status, ingredients, nutrition facts, allergen warnings (`NFR-29`), expiry date, and verified reviews.
  4. Customer with a `Delivered` order containing the product can publish a 1–5 star verified review (`FR-10`), automatically recalculating `avg_rating`.

### UC-DESC-04: Order Fulfilment and Delivery (`FR-25` to `FR-31`, `FR-33`)
- **Primary Actors:** Vendor, Administrator, Delivery Agent
- **Main Success Scenario:**
  1. Vendor accepts incoming `Confirmed` order (`Preparing`), packs items, and marks `ReadyForPickup`.
  2. Administrator assigns the ready order to an available Delivery Agent (`deliveries.status='Assigned'`).
  3. Delivery Agent marks `PickedUp` $\to$ `OutForDelivery` with live GPS coordinates and ETA.
  4. Customer monitors live 5-step progress stepper, courier contact details, vehicle plate, and ETA on `/orders/<id>`.
  5. Delivery Agent marks `Delivered`; if payment method was `CashOnDelivery`, system automatically settles `payment_status='Paid'`.

### UC-DESC-05: Cancel Order and Process Refund (`FR-24`, `FR-28`)
- **Primary Actor:** Customer | **Secondary Actors:** Payment Gateway
- **Pre-condition:** Order status is `Confirmed`, `Preparing`, or `ReadyForPickup` (not yet `OutForDelivery`).
- **Main Success Scenario:** Customer submits cancellation reason $\to$ System restores product `stock_quantity` (clearing `is_out_of_stock`) $\to$ If paid online, `PaymentStrategy.refund()` executes reversal and records row in `refunds` $\to$ Order status becomes `Cancelled`.
- **Exception:** If status is `OutForDelivery` or `Delivered`, automated cancellation is denied and customer is directed to Customer Support.

### UC-DESC-06: Log In, Account Lockout & Session Security (`FR-3`, `FR-4`, `NFR-6`, `NFR-8..10`) — *Added in Phase 2*
- **Primary Actor:** User (Customer, Vendor, Delivery Agent, Administrator)
- **Main Success Scenario:** User submits email/phone and password $\to$ System verifies account is not `Suspended`/`Deleted`/`Locked` and checks `bcrypt` hash $\to$ Resets `failed_login_attempts=0`, starts session with 30-min inactivity timestamp (`NFR-10`), and routes to role-specific workspace (`NFR-8`).
- **Exception (`NFR-9`):** On 5th consecutive failed password attempt, System sets `locked_until = now + 15 min`, emits `ACCOUNT_LOCKED` to `AuditLogObserver`, and rejects all attempts during lockout window. Includes **Forgot Password** OTP reset flow (`FR-4`).

### UC-DESC-07: Manage Persistent Shopping Cart (`FR-11` to `FR-14`) — *Added in Phase 2*
- **Primary Actor:** Customer
- **Main Success Scenario:** Customer adds product $\to$ System verifies `is_out_of_stock == 0` and requested quantity $\le$ `stock_quantity` $\to$ Persists line item in `shopping_carts` / `cart_items` across sessions (`FR-14`) $\to$ Computes subtotal, 14% VAT, delivery fee (`0.00` EGP if subtotal $\ge 400$ EGP else `25.00` EGP), and grand total.
- **Alternative:** Customer updates quantity (setting `0` removes item) or clicks delete icon.

### UC-DESC-08: Vendor Manage Products & Stock Alerts (`FR-32`, `FR-34`, `FR-35`) — *Added in Phase 2*
- **Primary Actor:** Vendor | **Secondary Actors:** `InventoryAlertObserver`
- **Main Success Scenario:** Vendor opens `/vendor`, publishes new products (EN/AR names, category, price, stock, allergens, expiry) or edits existing stock quantities.
- **Business Rules:** Setting `stock_quantity = 0` automatically sets `is_out_of_stock = 1` (`FR-34`) and emits `OUT_OF_STOCK_ALERT`. Setting $0 < \text{qty} \le \text{low\_stock\_threshold}$ triggers `LOW_STOCK_ALERT` notification (`FR-35`) displayed in Vendor Hub.

### UC-DESC-09: Administrator Platform Governance & Reports (`FR-29`, `FR-36` to `FR-39`) — *Added in Phase 2*
- **Primary Actor:** Administrator
- **Main Success Scenario:** Administrator opens `/admin` (`@role_required('Administrator')`) to: (a) activate/suspend/soft-delete user accounts (`FR-36`); (b) add categories & toggle vendor status (`FR-37`); (c) create promotional codes (`FR-38`); (d) assign ready orders to delivery agents (`FR-29`); and (e) generate `Sales`, `Orders`, `Revenue`, or `User Activity` reports via `ReportGeneratorFactory` with 1-click CSV export (`FR-39`).

### UC-DESC-10: Submit & Resolve Customer Support Tickets (`FR-40`, `FR-41`) — *Added in Phase 2*
- **Primary Actors:** Customer (Reporter), Administrator (Resolver)
- **Main Success Scenario:** Customer visits `/support`, selects ticket type (`OrderIssue`, `Complaint`, `Inquiry`), issue category (`MissingItem`, `DamagedItem`, `ExpiredItem`, `LateDelivery`, `PaymentIssue`, `General`), optional order reference, subject, and description $\to$ System creates `TKT-YYYYMMDD-XXXX`. Administrator reviews ticket queue on `/admin`, posts official response into `ticket_responses`, updates status (`InProgress`/`Resolved`/`Closed`), and `NotificationObserver` alerts the customer.
