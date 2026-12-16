# Use Case Specifications
## Online Food Shopping Platform (Phase 1)
**Standard:** UML 2.5 / Lecture 4 & Tutorial 3 Aligned  
**Source Document:** Software Requirements Specification (IEEE 830), Version 1.0  

---

## 1. Architectural Overview & Complexity Management
In according with **Lecture 4 (Slide 49–50)** on *“Avoiding Over-Complex Use Case Diagrams”*, modeling an entire enterprise system within a single diagram can obscure requirements and lead to visual clutter. The general approach is to partition the system into higher-level **packages (modules)**, and then provide detailed use case diagrams for each subsystem.

The Online Food Shopping Platform is structured into eight cohesive packages:
1. **UC-PKG 1: Account & Authentication** (Visitor, Customer, Vendor, Delivery Agent, Admin, SMS/Email Gateway)
2. **UC-PKG 2: Customer: Product Browsing & Shopping Cart** (Customer)
3. **UC-PKG 3: Customer: Checkout & Payment** (Customer, Payment Gateway, SMS/Email Gateway)
4. **UC-PKG 4: Customer: Order Tracking, Management & Support** (Customer, Map Service, Payment Gateway, SMS Gateway)
5. **UC-PKG 5: Vendor: Product, Inventory & Order Management** (Vendor, SMS/Email Gateway)
6. **UC-PKG 6: Delivery Agent: Delivery Management** (Delivery Agent, Map Service, Push Notification Gateway)
7. **UC-PKG 7: Administrator: Platform Administration** (Administrator, SMS/Email Gateway)

### 1.1 Diagram 0: System Overview (Package Level)
![System Overview Package Level](UC0_System_Overview.png)

---

## 2. Actor Catalog and Hierarchy
In UML, an actor represents an external role interacting with the system (**Lecture 4 Slide 37–38**, **Tutorial 4/5 Slide 22**). 

### 2.1 Actor Generalization
Common behaviors (such as log in, log out, password reset, and profile management) are abstracted into the generalized actor **User**. Four specialized actors inherit from User:
- **Customer:** General public user purchasing food and groceries.
- **Vendor:** Store owner or merchant managing product catalogues, pricing, stock levels, and order fulfillment.
- **Delivery Agent:** Driver or courier fulfilling transportation and handover.
- **Administrator:** Technical and operational personnel supervising accounts, categories, promotions, and generating executive reports.

### 2.2 Secondary / Supporting Actors
Shown on the right side of the system boundary as external systems:
- **Payment Gateway:** External PCI DSS-compliant service processing online card/wallet payments and refund disbursements (FR-20, FR-21, FR-24).
- **SMS / Email / Push Service:** External messaging gateway delivering OTP verification codes and real-time transaction updates (FR-2, FR-4, FR-26, FR-35).
- **Map / Geolocation Service:** Provides digital mapping, geocoding of customer delivery addresses, route calculation, and courier live location telemetry (FR-15, FR-31).

---

## 3. Subsystem Use Case Diagrams

### 3.1 Use Case Diagram 1 – Account & Authentication
- **SRS Scope:** FR-1, FR-2, FR-3, FR-4, FR-5, NFR-6, NFR-8, NFR-9, NFR-10, NFR-28, NFR-30.
- **Actors:** Visitor, User (Customer, Vendor, Delivery Agent, Administrator), SMS/Email Service.
- **Includes:** `Register` $\xrightarrow{\text{«include»}}$ `Verify Email / Phone (OTP or Link)`; `Reset Password` $\xrightarrow{\text{«include»}}$ `Verify Email / Phone (OTP or Link)`.
- **Extends:** `Lock Account Temporarily` $\xrightarrow{\text{«extend»}}$ `Log In` *[Condition: 5 consecutive failed attempts]*; `Manage Delivery Addresses` $\xrightarrow{\text{«extend»}}$ `Manage Profile` *[Condition: Customer edits addresses]*.

![Account and Authentication](UC1_Account_and_Authentication.png)

---

### 3.2 Use Case Diagram 2 – Customer: Product Browsing & Shopping Cart
- **SRS Scope:** FR-6, FR-7, FR-8, FR-9, FR-10, FR-11, FR-12, FR-13, FR-14, NFR-1, NFR-2, NFR-29.
- **Actors:** Customer.
- **Includes:** `View Product Details` $\xrightarrow{\text{«include»}}$ `View Ratings & Reviews`; `View Cart`, `Update Cart Quantity`, `Remove from Cart` $\xrightarrow{\text{«include»}}$ `Calculate Subtotal, Tax, Fees & Total`.
- **Extends:** `Filter & Sort Results` $\xrightarrow{\text{«extend»}}$ `Browse Products by Category` and `Search Products` *[Condition: User applies filter/sort]*; `Submit Rating & Review` $\xrightarrow{\text{«extend»}}$ `View Product Details` *[Condition: Product was previously purchased]*.

![Product Browsing and Cart](UC2_Product_Browsing_and_Cart.png)

---

### 3.3 Use Case Diagram 3 – Customer: Checkout & Payment
- **SRS Scope:** FR-15, FR-16, FR-17, FR-18, FR-19, FR-20, FR-21, FR-22, FR-23, NFR-4, NFR-7.
- **Actors:** Customer, SMS/Email Service, Payment Gateway.
- **Includes:** `Place Order` $\xrightarrow{\text{«include»}}$ `Select Delivery Address`, `Choose Delivery Time Slot`, `Review Order Summary`, `Send Order Confirmation`, and `Make Payment`. `Make Payment` $\xrightarrow{\text{«include»}}$ `Notify Payment Status`.
- **Extends:** `Apply Promo Code / Voucher` $\xrightarrow{\text{«extend»}}$ `Place Order` *[Condition: Customer possesses a valid coupon]*; `Process Online Payment` $\xrightarrow{\text{«extend»}}$ `Make Payment` *[Condition: Card / digital wallet selected]*; `Pay Cash on Delivery` $\xrightarrow{\text{«extend»}}$ `Make Payment` *[Condition: Cash on delivery selected]*.

![Checkout and Payment](UC3_Checkout_and_Payment.png)

---

### 3.4 Use Case Diagram 4 – Customer: Order Tracking, Management & Support
- **SRS Scope:** FR-24, FR-25, FR-26, FR-27, FR-28, FR-40, FR-41.
- **Actors:** Customer, Map Service, SMS/Email/Push Service, Payment Gateway.
- **Includes:** `Report Order Issue` $\xrightarrow{\text{«include»}}$ `Submit Support Ticket`.
- **Extends:** `View Delivery Agent Details & ETA` $\xrightarrow{\text{«extend»}}$ `Track Order Status` *[Condition: Order status = Out for Delivery]*; `Reorder Previous Order` $\xrightarrow{\text{«extend»}}$ `View Order History` *[Condition: Customer selects a past completed order]*; `Process Refund` $\xrightarrow{\text{«extend»}}$ `Cancel Order` *[Condition: Order was paid online]*.

![Order Management and Support](UC4_Order_Management_and_Support.png)

---

### 3.5 Use Case Diagram 5 – Vendor: Product, Inventory & Order Management
- **SRS Scope:** FR-32, FR-33, FR-34, FR-35.
- **Actors:** Vendor, SMS/Email Service.
- **Extends:** `Mark Product as Out of Stock` $\xrightarrow{\text{«extend»}}$ `Update Stock Quantity` *[Condition: Quantity reaches zero]*; `Receive Low-Stock Alert` $\xrightarrow{\text{«extend»}}$ `Update Stock Quantity` *[Condition: Quantity falls below defined threshold]*; `Accept Order` and `Reject Order` $\xrightarrow{\text{«extend»}}$ `View Incoming Orders` *[Condition: Vendor reviews incoming order]*.

![Vendor Management](UC5_Vendor_Management.png)

---

### 3.6 Use Case Diagram 6 – Delivery Agent: Delivery Management
- **SRS Scope:** FR-29, FR-30, FR-31.
- **Actors:** Delivery Agent, Map Service, SMS/Email/Push Service.
- **Includes:** `Update Delivery Status` $\xrightarrow{\text{«include»}}$ `Share Live GPS Location` and `Notify Customer of Status Change`.
- **Extends:** `Navigate to Customer Address` $\xrightarrow{\text{«extend»}}$ `View Assigned Orders` *[Condition: Agent requests GPS route]*; `Mark Order as Delivered` $\xrightarrow{\text{«extend»}}$ `Update Delivery Status` *[Condition: Courier hands parcel to customer]*.

![Delivery Management](UC6_Delivery_Management.png)

---

### 3.7 Use Case Diagram 7 – Administrator: Platform Administration
- **SRS Scope:** FR-29, FR-36, FR-37, FR-38, FR-39, FR-40.
- **Actors:** Administrator, SMS/Email/Push Service.
- **Includes:** `Manage User Accounts` $\xrightarrow{\text{«include»}}$ `View User Accounts`; `Assign Order to Delivery Agent` $\xrightarrow{\text{«include»}}$ `Notify Delivery Agent`.
- **Extends:** `Suspend Account` and `Delete Account` $\xrightarrow{\text{«extend»}}$ `Manage User Accounts`; `Sales Report`, `Order Report`, `Revenue Report`, `User Activity Report` $\xrightarrow{\text{«extend»}}$ `Generate Reports` *[Condition: Admin selects report category]*.

![Administration](UC7_Administration.png)

---

## 4. Detailed Formal Use Case Descriptions
Following the exact templates taught in **Lecture 4 (Slide 29–35)** and **Tutorial 3 (Slide 26–27)**.

### UC-DESC-01: Place Order and Checkout
- **Use Case ID:** UC-01
- **Use Case Name:** Place Order and Checkout
- **Initiator (Primary Actor):** Customer
- **Secondary Actors:** Payment Gateway, SMS/Email Service
- **Goal:** Allow a customer to purchase items stored in their shopping cart by selecting an address, delivery time slot, applying optional promotions, and paying online or via Cash on Delivery.
- **Pre-conditions:**
  1. Customer is securely logged into their account.
  2. Shopping cart contains at least one active product.
  3. All selected products are currently in stock.
- **Post-conditions:**
  1. A unique order record is created with status `'Confirmed'`.
  2. Product inventory counts are decremented accordingly.
  3. Shopping cart is cleared.
  4. Order confirmation with unique order ID and e-invoice is delivered via SMS/Email.
  5. Vendor receives incoming order notification.

#### Main Success Scenario (Basic Flow):
1. Customer views shopping cart and clicks **"Proceed to Checkout"**.
2. System validates cart contents and confirms stock availability for each line item.
3. System displays customer's saved delivery addresses and available delivery time slots.
4. Customer selects a delivery address (or inputs a new address) and chooses a preferred time slot.
5. Customer enters an optional promo code; system validates the code, applies the discount, and recalculates the order total.
6. System displays the comprehensive order summary: items, quantities, subtotal, taxes, delivery fee, discounts, and final total.
7. Customer selects **Credit/Debit Card** payment method and clicks **"Confirm & Pay"**.
8. System sends payment charge request to the external Payment Gateway.
9. Payment Gateway verifies cardholder credentials, authorizes transaction, and returns a success confirmation.
10. System generates a unique Order ID (`order_number`), updates order status to `'Confirmed'`, generates an electronic tax invoice, and clears the customer's cart.
11. System triggers asynchronous notifications: confirmation email/SMS with invoice sent to the customer, and an order alert sent to the fulfilling vendor.
12. System displays order confirmation screen with order tracking link.

#### Alternative Flows:
- **4a. New Address Entry:** Customer enters a new physical address. System geocodes coordinates via Map Service, saves address to user profile, and sets it as the active checkout address.
- **5a. No Promo Code:** Customer skips promo entry; system proceeds with standard subtotal and fee calculation.
- **7a. Cash on Delivery (COD) Selected:**
  1. Customer selects **Cash on Delivery**.
  2. System records payment status as `'Pending - Cash on Delivery'`.
  3. System skips payment gateway charge and proceeds directly to Step 10.

#### Exceptions (Failure Flows):
- **2a. Product Out of Stock:** One or more cart items are no longer available in the requested quantity. System notifies customer, highlights unavailable items, recalculates totals, and halts checkout until the cart is updated.
- **5b. Invalid / Expired Promo Code:** Entered promo code is invalid, expired, or subtotal is below minimum order threshold. System alerts customer with clear error message; order total remains unchanged.
- **9a. Online Payment Declined:** Payment Gateway returns authorization failure (e.g., insufficient funds, card expired, 3D Secure verification failed). System displays explicit error message, maintains order draft in cart, and prompts customer to re-enter card details or select an alternative payment method.

---

### UC-DESC-02: Register and Verify Account
- **Use Case ID:** UC-02
- **Use Case Name:** Register and Verify Account
- **Initiator (Primary Actor):** Visitor (Unregistered User)
- **Secondary Actors:** SMS / Email Service
- **Goal:** Enable a new user to establish an authenticated, verified user account with data protection consent.
- **Pre-conditions:** Visitor is not currently logged into the platform.
- **Post-conditions:** A new user record is created with `status = 'Active'` and `is_verified = TRUE`. Customer or appropriate role profile is provisioned.

#### Main Success Scenario:
1. Visitor navigates to registration page.
2. Visitor enters full name, email address, phone number, secure password, and checks explicit data protection consent checkbox (complying with Egypt Law 151/2020).
3. Visitor clicks **"Register"**.
4. System validates syntax, checks password complexity, and confirms that neither email nor phone number already exists in the database.
5. System hashes password using bcrypt, creates an unverified account (`is_verified = FALSE`), and generates a time-limited one-time password (OTP).
6. System requests SMS/Email Service to transmit the OTP to the user.
7. System displays OTP entry modal.
8. User inputs received OTP code and submits.
9. System validates OTP against stored hash and checks that expiration window (e.g., 10 minutes) has not elapsed.
10. System sets `is_verified = TRUE`, initializes default user settings and shopping cart, and displays registration success screen redirecting to Log In.

#### Alternative & Exception Flows:
- **4a. Duplicate Email/Phone:** System detects existing account and displays: *"An account with this email/phone already exists. Please log in or reset password."*
- **9a. Incorrect OTP:** System displays error: *"Invalid verification code. Please check and retry."*
- **9b. Expired OTP:** System notifies user that code expired and offers a **"Resend Code"** action, resetting the timer.

---

### UC-DESC-03: Browse, Search and View Products
- **Use Case ID:** UC-03
- **Use Case Name:** Browse, Search and View Products
- **Initiator (Primary Actor):** Customer / Visitor
- **Secondary Actors:** None
- **Goal:** Allow users to discover products by browsing category taxonomies, performing text searches, applying multi-attribute filters, and inspecting comprehensive food safety and nutritional details.
- **Pre-conditions:** Platform product catalogue is available and operational.
- **Post-conditions:** Filtered product listing or comprehensive product details page displayed to the user.

#### Main Success Scenario:
1. User selects a product category (e.g., *Dairy & Eggs*, *Fruits & Vegetables*) or types keywords into the global search bar.
2. System queries active catalogue and returns matching items with images, title, brand, price, discount price, and customer review star ratings within 2 seconds (NFR-2).
3. User selects filter options: price range, brand, in-stock only, or minimum star rating, and selects sort order (e.g., *Price: Low to High*, *Highest Rated*).
4. System updates results in real time.
5. User clicks on a specific product card.
6. System displays product details page featuring: high-resolution image gallery, price, current stock availability, detailed ingredient list, nutritional values, allergen warnings, and historical customer reviews.

#### Alternative Flows:
- **2a. Zero Search Results:** System displays *"No products found matching your search"*, accompanied by suggested popular categories and keyword corrections.

---

### UC-DESC-04: Order Fulfilment and Delivery
- **Use Case ID:** UC-04
- **Use Case Name:** Order Fulfilment and Delivery
- **Initiator (Primary Actor):** System / Vendor
- **Secondary Actors:** Delivery Agent, Customer, Map Service, Push Notification Service
- **Goal:** Coordinate the preparation, packing, assignment, transit, real-time GPS tracking, and handover of customer orders.
- **Pre-conditions:** Order exists with status `'Confirmed'`.
- **Post-conditions:** Order status reaches `'Delivered'`, customer receives order, invoice is finalized, and delivery agent is released.

#### Main Success Scenario:
1. Vendor receives new order notification on dashboard and reviews line items.
2. Vendor clicks **"Accept Order"**; system updates order status to `'Preparing'` and pushes status notification to customer.
3. Vendor packs the items and marks order as **"Ready for Delivery"**.
4. System (or Administrator) assigns the order to an available nearby Delivery Agent.
5. Delivery Agent receives dispatch notification on mobile app, views vendor address, and accepts assignment.
6. Delivery Agent arrives at store, collects package, verifies order ID, and clicks **"Order Picked Up"**.
7. System updates order status to `'Out for Delivery'` and pushes notification to customer.
8. Delivery Agent opens turn-by-turn directions via Map Service; system streams live GPS coordinates and dynamic ETA to customer's tracking screen.
9. Delivery Agent arrives at customer location, hands over food items, collects cash payment (if COD), and taps **"Delivered"**.
10. System marks order as `'Delivered'`, marks payment as `'Paid'` (if COD), sends electronic tax invoice to customer, and prompts customer to rate the order and items.

#### Alternative Flows:
- **2a. Vendor Rejects Order:** Vendor cannot fulfill (e.g., unexpected stock deficit). Vendor inputs rejection reason. System updates status to `'Rejected'`, initiates automatic online payment refund (if paid online), and notifies customer.

---

### UC-DESC-05: Cancel Order and Process Refund
- **Use Case ID:** UC-05
- **Use Case Name:** Cancel Order and Process Refund
- **Initiator (Primary Actor):** Customer
- **Secondary Actors:** Payment Gateway, SMS/Email Service
- **Goal:** Allow a customer to cancel an order prior to dispatch and receive a prompt financial refund if paid online.
- **Pre-conditions:** Customer has an active order with status `'Confirmed'` or `'Preparing'` (order has not yet been marked `'Out for Delivery'`).
- **Post-conditions:** Order status is set to `'Cancelled'`, inventory stock quantities are restored, and electronic refund is credited to customer's original payment method.

#### Main Success Scenario:
1. Customer opens order history and selects active order.
2. Customer clicks **"Cancel Order"**.
3. System verifies that order status is prior to dispatch (`'Out for Delivery'`).
4. System prompts customer to confirm cancellation and select reason (e.g., placed by mistake, delivery time conflict).
5. Customer confirms cancellation.
6. System updates status to `'Cancelled'`, records timestamp and reason, and automatically restores stock counts in inventory.
7. System checks original payment method: if paid online via Card or Digital Wallet, system generates a refund request and transmits reversal to the Payment Gateway.
8. Payment Gateway processes refund settlement and returns success code.
9. System marks payment as `'Refunded'`, logs audit entry, and dispatches refund receipt and cancellation notice via SMS/Email.

#### Alternative & Exception Flows:
- **3a. Order Already Dispatched:** If status is already `'Out for Delivery'`, system denies immediate automated cancellation and presents message: *"This order has already been dispatched with the courier. Please contact Customer Support to arrange a return."*
- **7a. Cash on Delivery:** If payment method was COD, no monetary refund is necessary. System immediately closes order with zero financial transaction.
- **8a. Gateway Refund Failure:** If gateway returns communication error, system records refund as `'Pending'` and alerts administrator for manual settlement investigation.
