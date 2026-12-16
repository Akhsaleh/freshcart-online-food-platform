# Activity Diagram Specifications
## Online Food Shopping Platform (Phase 1)
**Standard:** UML 2.5 / Lecture 4 & Tutorial 3 Aligned  
**Source Document:** Software Requirements Specification (IEEE 830), Version 1.0  

---

## 1. Introduction: Business Processes vs. Business Rules
As highlighted in **Lecture 4 (Slide 2–6)** and **Tutorial 3 (Slide 5–6)**:
- **Business Processes** define *what* is executed in a business, by *whom*, in *what sequence*, requiring *which resources*, and leading to *what outcomes*. They represent workflows that produce results of observable value to stakeholders.
- **Business Rules** represent constraints that govern how the business operates (e.g., maximum books on loan in a library, or in our case: maximum 5 failed login attempts before lockout, mandatory OTP verification, zero-negative stock constraints, and non-cancellable orders once dispatched).
- **UML Activity Diagrams** model the dynamic flow of control from one action state to another, including branching decisions, merging paths, concurrent execution, and role allocation via **swimlanes**.

---

## 2. UML Activity Diagram Notational Reference
In accordance with **Lecture 4 (Slide 10–22)** and **Tutorial 3 (Slide 8–19)**:

| Symbol / Element | UML Notation | Semantic Meaning & Rules |
| :--- | :--- | :--- |
| **Initial State** | Solid black filled circle ($\bullet$) | Entry point of the workflow. Exactly one initial state per activity process. |
| **Action / Activity State** | Rounded rectangle | Execution of an atomic action performed by a user role or the automated system. |
| **Control Flow** | Solid line with arrowhead ($\to$) | Transition of control from the completion of one action to the start of the next. |
| **Decision Node** | Diamond shape with 1 input, $\ge 2$ outputs | Evaluates mutually exclusive conditions. Outgoing edges carry Boolean **guards** in square brackets (e.g., `[yes]`, `[no]`). Exactly one guard must evaluate to true. |
| **Merge Node** | Diamond shape with $\ge 2$ inputs, 1 output | Joins alternative (non-concurrent) paths back into a single sequence. |
| **Fork Node** | Solid thick horizontal bar with 1 input, $\ge 2$ outputs | Splits control into two or more **concurrent (parallel)** activities running simultaneously. |
| **Join Node** | Solid thick horizontal bar with $\ge 2$ inputs, 1 output | Synchronizes parallel threads. Outgoing transition commences only after **all** incoming activities finish. |
| **Final State** | Circle enclosing a solid black dot ($\odot$) | Marks successful termination of the process or a terminal failure exit. |
| **Swimlanes (Partitions)** | Vertical columnar compartments | Group actions according to the role or system component responsible for performing them. |

---

## 3. Catalog of Activity Diagrams

### 3.1 Activity Diagram 1: Register and Verify Account
- **SRS Scope:** FR-1, FR-2, NFR-6, NFR-28, NFR-30.
- **Swimlanes:** `Visitor / User`, `System`, `SMS / Email Service`.
- **Decisions & Guards:**
  - `[Input valid and unique?]:` If `[no]`, routes back to registration form with validation errors; if `[yes]`, persists unverified account and generates OTP.
  - `[Code valid and not expired?]:` If `[no]`, displays error and prompts retry; if `[yes]`, activates account.

![Register and Verify Account](AD1_Register_and_Verify_Account.png)

#### Workflow Narrative:
1. Visitor loads the registration page, fills in credentials, checks the data protection consent box, and submits.
2. System validates email and phone uniqueness and password strength. If validation fails, error is displayed to visitor.
3. System hashes password with bcrypt, saves unverified user profile, and generates a time-limited OTP.
4. SMS / Email Service dispatches the code to the user.
5. User enters code; System validates hash and expiry. Upon verification, the user account is activated and redirected to Log In.

---

### 3.2 Activity Diagram 2: Log In and Account Locking
- **SRS Scope:** FR-3, NFR-6, NFR-8, NFR-9, NFR-10.
- **Swimlanes:** `User`, `System`.
- **Decisions & Guards:**
  - `[Account locked?]:` If `[yes]`, rejects attempt immediately and halts.
  - `[Credentials valid?]:` If `[yes]`, resets failed counter and generates session; if `[no]`, increments failed attempt counter.
  - `[5 consecutive failures?]:` If `[yes]`, triggers business rule **NFR-9** locking the account temporarily; if `[no]`, loops back for re-entry.

![Log In](AD2_Log_In.png)

---

### 3.3 Activity Diagram 3: Browse, Search and View Products
- **SRS Scope:** FR-6, FR-7, FR-8, FR-9, FR-10, NFR-1, NFR-2, NFR-29.
- **Swimlanes:** `Customer`, `System`.
- **Decisions & Guards:**
  - `[Results found?]:` If `[no]`, displays helpful zero-results view and loops back; if `[yes]`, renders product grid.
  - `[Filter / sort requested?]:` If `[yes]`, applies parameters and updates list dynamically; if `[no]`, waits for product selection.

![Browse Search View Products](AD3_Browse_Search_View_Products.png)

---

### 3.4 Activity Diagram 4: Manage Shopping Cart
- **SRS Scope:** FR-11, FR-12, FR-13, FR-14.
- **Swimlanes:** `Customer`, `System`.
- **Decisions & Guards:**
  - `[In stock?]:` Verifies inventory before adding. If `[no]`, displays "Out of Stock"; if `[yes]`, appends item to persistent cart.
  - `[Modify cart?]:` If `[yes]`, customer updates quantity or removes item, triggering automated recalculation of subtotals, VAT, and shipping fees.

![Manage Shopping Cart](AD4_Manage_Shopping_Cart.png)

---

### 3.5 Activity Diagram 5: Checkout, Payment and Place Order
- **SRS Scope:** FR-13, FR-15 to FR-23, NFR-4, NFR-7.
- **Swimlanes:** `Customer`, `System`, `Payment Gateway`.
- **Concurrency (Fork & Join):** Upon successful payment confirmation, a **Fork** splits into two parallel system tasks:
  1. Sending formal order confirmation and e-invoice to customer via SMS/Email.
  2. Notifying the fulfilling vendor and debiting real-time inventory stock.
  A **Join** synchronizes both paths before rendering the final confirmation screen.

![Checkout Payment Place Order](AD5_Checkout_Payment_Place_Order.png)

---

### 3.6 Activity Diagram 6: Order Fulfilment and Delivery (Full Lifecycle)
- **SRS Scope:** FR-25 to FR-31, FR-33.
- **Swimlanes (5 Partitions):** `Customer`, `System`, `Vendor`, `Administrator`, `Delivery Agent` (directly implementing Tutorial 3 Slide 32 requirement).
- **Concurrency (Fork & Join):** When the delivery agent collects the package and sets status to `'Out for Delivery'`, a **Fork** activates two concurrent processes:
  - Delivery Agent drives towards destination, broadcasting real-time GPS telemetry via Map Service.
  - Customer tracks live vehicle movement, courier name, contact info, and dynamic estimated arrival time (ETA) on the mobile application.
  A **Join** synchronizes upon parcel handover.

![Order Fulfilment and Delivery](AD6_Order_Fulfilment_and_Delivery.png)

---

### 3.7 Activity Diagram 7: Cancel Order and Refund
- **SRS Scope:** FR-24, FR-28.
- **Swimlanes:** `Customer`, `System`, `Payment Gateway`.
- **Decisions & Guards:**
  - `[Already dispatched?]:` If `[yes]`, halts with refusal message; if `[no]`, prompts cancellation confirmation.
  - `[Paid online?]:` If `[yes]`, dispatches automated reversal to Payment Gateway; if `[no]` (COD), closes order without financial settlement.

![Cancel Order and Refund](AD7_Cancel_Order_and_Refund.png)

---

### 3.8 Activity Diagram 8: Vendor Manages Products and Stock
- **SRS Scope:** FR-32, FR-34, FR-35.
- **Swimlanes:** `Vendor`, `System`.
- **Decisions & Guards:**
  - `[Stock = 0?]:` System automatically marks item as `'Out of Stock'` (FR-34).
  - `[Stock below threshold?]:` System dispatches automated SMS/Email low-stock alert to the vendor (FR-35).

![Vendor Manage Products and Stock](AD8_Vendor_Manage_Products_and_Stock.png)

---

### 3.9 Activity Diagram 9: Submit Support Ticket & Report Order Issue
- **SRS Scope:** FR-40, FR-41.
- **Swimlanes:** `Customer`, `System`, `Administrator`.
- **Concurrency (Fork & Join):** Once ticket is validated and saved, a **Fork** concurrently sends an acknowledgment email to the customer and alerts the administration support queue.

![Submit Support Ticket](AD9_Submit_Support_Ticket.png)

---

### 3.10 Activity Diagram 10: Admin Creates Promotion
- **SRS Scope:** FR-38.
- **Swimlanes:** `Administrator`, `System`.
- **Decisions & Guards:** Validates promo code uniqueness, dates, discount values, and usage caps before publishing.

![Admin Create Promotion](AD10_Admin_Create_Promotion.png)

---

### 3.11 Activity Diagram 11: Admin Generates Platform Report
- **SRS Scope:** FR-39.
- **Swimlanes:** `Administrator`, `System`.
- **Decisions & Guards:** Queries multi-table transactional data across sales, orders, revenue, and active accounts, compiling data into visual dashboards and tabular formats.

![Admin Generate Report](AD11_Admin_Generate_Report.png)
