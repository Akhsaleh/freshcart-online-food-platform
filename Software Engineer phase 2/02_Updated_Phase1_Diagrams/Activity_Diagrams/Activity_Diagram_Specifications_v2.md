# Activity Diagram Specifications (v2.0 — Phase 2 Updated)
## FreshCart Online Food Shopping Platform
**Phase 1 Gap Fixed:** Added **`AD12_Admin_Manage_Users_Categories_Vendors.png`** to eliminate the `-` gap for `FR-36` / `FR-37` in Phase 1's traceability matrix.

| ID | Diagram File | Swimlanes | Key Decisions & Concurrency | SRS Coverage |
| :--- | :--- | :--- | :--- | :--- |
| `AD1` | `AD1_Register_and_Verify_Account.png` | Visitor, System, SMS/Email | `[Input valid & unique?]`, `[OTP valid?]` | FR-1, FR-2, NFR-28, NFR-30 |
| `AD2` | `AD2_Log_In.png` | User, System | `[Account locked?]`, `[Valid?]`, `[5 failures?]` | FR-3, NFR-6, NFR-9 |
| `AD3` | `AD3_Browse_Search_View_Products.png` | Customer, System | `[Results found?]`, `[Filter/sort?]` | FR-6..10, NFR-2, NFR-29 |
| `AD4` | `AD4_Manage_Shopping_Cart.png` | Customer, System | `[In stock?]`, `[Modify cart?]` | FR-11..14 |
| `AD5` | `AD5_Checkout_Payment_Place_Order.png` | Customer, System, Payment Gateway | Fork/Join parallel invoice & vendor alert | FR-13, FR-15..23, NFR-7 |
| `AD6` | `AD6_Order_Fulfilment_and_Delivery.png` | Customer, System, Vendor, Admin, Agent | 5 swimlanes; Fork/Join GPS tracking | FR-25..31, FR-33 |
| `AD7` | `AD7_Cancel_Order_and_Refund.png` | Customer, System, Payment Gateway | `[Already dispatched?]`, `[Paid online?]` | FR-24, FR-28 |
| `AD8` | `AD8_Vendor_Manage_Products_and_Stock.png` | Vendor, System | `[qty == 0?]`, `[qty <= threshold?]` | FR-32, FR-34, FR-35 |
| `AD9` | `AD9_Submit_Support_Ticket.png` | Customer, System, Administrator | `[Order-related?]` | FR-40, FR-41 |
| `AD10` | `AD10_Admin_Create_Promotion.png` | Administrator, System | `[Code unique & dates valid?]` | FR-38 |
| `AD11` | `AD11_Admin_Generate_Report.png` | Administrator, System | `[Report type?]` (`sales/orders/revenue/users`) | FR-39 |
| **`AD12`** | **`AD12_Admin_Manage_Users_Categories_Vendors.png`** | **Administrator, System** | **`[Select Task?]`, Fork/Join Audit Log & KPI refresh** | **FR-36, FR-37** |
