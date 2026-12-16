# Database Specifications
## Online Food Shopping Platform (Phase 1)
**Document Version:** 1.0  
**Standard:** IEEE Std 830-1998 Aligned  
**Target RDBMS:** PostgreSQL 14+ / MySQL 8.0+ Compatible  

---

## 1. Introduction and Objectives
The database for the **Online Food Shopping Platform** provides a highly scalable, secure, and normalized relational data model designed to support the system's core business functions:
- Role-based user authentication and verification (FR-1 to FR-5)
- Multilingual product browsing, category management, and inventory tracking (FR-6 to FR-10, FR-32, FR-34, FR-35)
- Cross-device persistent shopping carts (FR-11 to FR-14)
- Multi-step checkout, flexible payment handling, and electronic invoicing (FR-15 to FR-24)
- Real-time order fulfillment, GPS tracking, and delivery logistics (FR-25 to FR-31)
- Platform administration, promotion management, and customer support (FR-36 to FR-41)

### 1.1 Non-Functional Requirements Addressed
- **NFR-1 & NFR-2 (Performance):** Page load < 3s and search results < 2s ensured via targeted B-Tree indexes on product names, categories, prices, ratings, and foreign keys.
- **NFR-3 (High Concurrency):** Relational design supporting 5,000+ concurrent users with row-level locking on inventory (`stock_quantity`) and order transitions.
- **NFR-6 (Password Security):** Storing salted bcrypt hashes (`password_hash VARCHAR(255)`), never plain text.
- **NFR-7 (PCI DSS Compliance):** No sensitive card numbers (PAN), CVVs, or cardholder credentials are stored. Payments rely on tokenized gateway transaction identifiers (`gateway_transaction_id`).
- **NFR-8 (Role-Based Access Control):** Dedicated user roles (`Customer`, `Vendor`, `DeliveryAgent`, `Administrator`) with role-specific profile extensions.
- **NFR-9 (Account Protection):** Tracking consecutive failed attempts (`failed_login_attempts`) and lock timestamp (`locked_until`).
- **NFR-13 & NFR-15 (Data Reliability & Backup):** Strict ACID transactional consistency and referential integrity (`RESTRICT`/`CASCADE` controls) preventing orphan records.
- **NFR-28 (Egypt Personal Data Protection Law No. 151 of 2020):** Explicit tracking of user consent (`consent_given_at`), account deletion mechanisms (`status = 'Deleted'`), and role segregation.
- **NFR-29 (Food Safety & Allergen Standards):** Dedicated attributes for ingredients, nutritional facts, allergen warnings, and expiry dates.

---

## 2. Entity Relationship Diagram (Relational Schema)
The diagram below visualizes all primary entities, their primary keys (PK), foreign keys (FK), attributes, and relationship cardinalities.

![Relational Schema Diagram](ERD_Relational_Schema.png)

---

## 3. Data Dictionary and Table Specifications

### 3.1 Table: `users`
- **Purpose:** Central entity for all registered platform accounts. Supports unified authentication and role-based access control.
- **SRS Traceability:** FR-1, FR-3, FR-4, FR-5, NFR-6, NFR-8, NFR-9, NFR-10, NFR-28.

| Column Name | Data Type | Nullable | Default | Constraints | Description |
| :--- | :--- | :---: | :---: | :--- | :--- |
| `user_id` | `SERIAL` / `INT` | No | Auto | **PK** | Unique identifier for each user |
| `full_name` | `VARCHAR(100)` | No | - | - | User's full display name |
| `email` | `VARCHAR(100)` | No | - | **UNIQUE** | User's unique login email |
| `phone` | `VARCHAR(20)` | No | - | **UNIQUE** | User's unique phone number (international format) |
| `password_hash` | `VARCHAR(255)` | No | - | - | Salted bcrypt hash of password |
| `role` | `VARCHAR(20)` | No | - | `CHECK IN ('Customer', 'Vendor', 'DeliveryAgent', 'Administrator')` | Role for RBAC authorization |
| `preferred_language` | `VARCHAR(5)` | No | `'en'` | `CHECK IN ('en', 'ar')` | User's language preference (EN or AR) |
| `status` | `VARCHAR(20)` | No | `'Active'` | `CHECK IN ('Pending', 'Active', 'Suspended', 'Deleted')` | Account lifecycle state |
| `is_verified` | `BOOLEAN` | No | `FALSE` | - | Indicates OTP / email verification status |
| `failed_login_attempts` | `INT` | No | `0` | `CHECK (>= 0)` | Consecutive failed attempts counter |
| `locked_until` | `TIMESTAMP` | Yes | `NULL` | - | Temporary lock expiration timestamp |
| `created_at` | `TIMESTAMP` | No | `CURRENT_TIMESTAMP` | - | Account creation timestamp |
| `updated_at` | `TIMESTAMP` | No | `CURRENT_TIMESTAMP` | - | Timestamp of last profile update |

---

### 3.2 Table: `customers`
- **Purpose:** Specialization table for users registered as customers, tracking regulatory data consent.
- **SRS Traceability:** FR-1, FR-5, NFR-28, NFR-30.

| Column Name | Data Type | Nullable | Default | Constraints | Description |
| :--- | :--- | :---: | :---: | :--- | :--- |
| `customer_id` | `INT` | No | - | **PK, FK** $\to$ `users(user_id)` ON DELETE CASCADE | 1-to-1 link to base user record |
| `consent_given_at` | `TIMESTAMP` | No | `CURRENT_TIMESTAMP` | - | Timestamp when user consented to terms and privacy law |

---

### 3.3 Table: `vendors`
- **Purpose:** Specialization table for store owners/merchants selling food and groceries.
- **SRS Traceability:** FR-32, FR-33, FR-35, FR-37.

| Column Name | Data Type | Nullable | Default | Constraints | Description |
| :--- | :--- | :---: | :---: | :--- | :--- |
| `vendor_id` | `INT` | No | - | **PK, FK** $\to$ `users(user_id)` ON DELETE CASCADE | 1-to-1 link to user record |
| `store_name` | `VARCHAR(120)` | No | - | - | Trade/Store commercial name |
| `store_description` | `TEXT` | Yes | `NULL` | - | Brief store description and bio |
| `store_logo_url` | `VARCHAR(255)` | Yes | `NULL` | - | Path to store branding asset |
| `business_license_no` | `VARCHAR(50)` | Yes | `NULL` | - | Commercial registration / tax identification |
| `rating` | `DECIMAL(3,2)` | No | `5.00` | `CHECK (rating BETWEEN 1.00 AND 5.00)` | Cumulative aggregate store rating |
| `is_active` | `BOOLEAN` | No | `TRUE` | - | Indicates if store is active |
| `created_at` | `TIMESTAMP` | No | `CURRENT_TIMESTAMP` | - | Store registration date |

---

### 3.4 Table: `delivery_agents`
- **Purpose:** Specialization table for couriers delivering orders, capturing vehicle info and live GPS telemetry.
- **SRS Traceability:** FR-29, FR-30, FR-31.

| Column Name | Data Type | Nullable | Default | Constraints | Description |
| :--- | :--- | :---: | :---: | :--- | :--- |
| `agent_id` | `INT` | No | - | **PK, FK** $\to$ `users(user_id)` ON DELETE CASCADE | 1-to-1 link to courier user record |
| `vehicle_type` | `VARCHAR(30)` | No | - | `CHECK IN ('Motorcycle', 'Bicycle', 'Car', 'Van')` | Delivery vehicle mode |
| `license_plate` | `VARCHAR(20)` | Yes | `NULL` | - | Vehicle license plate number |
| `current_latitude` | `DECIMAL(9,6)` | Yes | `NULL` | - | Last reported GPS latitude |
| `current_longitude` | `DECIMAL(9,6)` | Yes | `NULL` | - | Last reported GPS longitude |
| `is_available` | `BOOLEAN` | No | `TRUE` | - | Agent readiness to take new deliveries |
| `active_deliveries_count` | `INT` | No | `0` | `CHECK (>= 0)` | Currently assigned active orders |

---

### 3.5 Table: `verification_codes`
- **Purpose:** Stores hashed one-time passwords (OTP) and verification tokens for registration and password resets.
- **SRS Traceability:** FR-2, FR-4.

| Column Name | Data Type | Nullable | Default | Constraints | Description |
| :--- | :--- | :---: | :---: | :--- | :--- |
| `code_id` | `SERIAL` / `INT` | No | Auto | **PK** | Unique code transaction identifier |
| `user_id` | `INT` | No | - | **FK** $\to$ `users(user_id)` ON DELETE CASCADE | User requesting verification |
| `code_hash` | `VARCHAR(255)` | No | - | - | Secure hash of generated OTP/token |
| `channel` | `VARCHAR(10)` | No | - | `CHECK IN ('SMS', 'Email')` | Transmission channel |
| `purpose` | `VARCHAR(30)` | No | - | `CHECK IN ('REGISTRATION_VERIFY', 'PASSWORD_RESET')` | Purpose of the code |
| `expires_at` | `TIMESTAMP` | No | - | - | Code validity cutoff time |
| `used_at` | `TIMESTAMP` | Yes | `NULL` | - | Timestamp when successfully consumed |
| `created_at` | `TIMESTAMP` | No | `CURRENT_TIMESTAMP` | - | Generation timestamp |

---

### 3.6 Table: `addresses`
- **Purpose:** Stores customer delivery locations, geo-coordinates, and apartment details.
- **SRS Traceability:** FR-5, FR-15.

| Column Name | Data Type | Nullable | Default | Constraints | Description |
| :--- | :--- | :---: | :---: | :--- | :--- |
| `address_id` | `SERIAL` / `INT` | No | Auto | **PK** | Address record identifier |
| `user_id` | `INT` | No | - | **FK** $\to$ `users(user_id)` ON DELETE CASCADE | Associated customer account |
| `label` | `VARCHAR(30)` | No | `'Home'` | - | User-friendly label (Home, Office, etc.) |
| `street` | `VARCHAR(150)` | No | - | - | Street name and building number |
| `building_no` | `VARCHAR(30)` | Yes | `NULL` | - | Building or premise identifier |
| `floor_no` | `VARCHAR(20)` | Yes | `NULL` | - | Floor number |
| `apartment_no` | `VARCHAR(20)` | Yes | `NULL` | - | Flat / suite number |
| `city` | `VARCHAR(50)` | No | - | - | City / Governorate |
| `state` | `VARCHAR(50)` | Yes | `NULL` | - | State / Province |
| `postal_code` | `VARCHAR(20)` | Yes | `NULL` | - | Postal / ZIP code |
| `latitude` | `DECIMAL(9,6)` | Yes | `NULL` | - | Geocoded latitude |
| `longitude` | `DECIMAL(9,6)` | Yes | `NULL` | - | Geocoded longitude |
| `is_default` | `BOOLEAN` | No | `FALSE` | - | Flags the primary checkout address |
| `created_at` | `TIMESTAMP` | No | `CURRENT_TIMESTAMP` | - | Record creation date |

---

### 3.7 Table: `categories`
- **Purpose:** Product classification hierarchy supporting multilingual names (English and Arabic).
- **SRS Traceability:** FR-6, FR-37.

| Column Name | Data Type | Nullable | Default | Constraints | Description |
| :--- | :--- | :---: | :---: | :--- | :--- |
| `category_id` | `SERIAL` / `INT` | No | Auto | **PK** | Category identifier |
| `parent_id` | `INT` | Yes | `NULL` | **FK** $\to$ `categories(category_id)` ON DELETE SET NULL | Self-referencing link for subcategories |
| `name_en` | `VARCHAR(100)` | No | - | - | Category title in English |
| `name_ar` | `VARCHAR(100)` | No | - | - | Category title in Arabic |
| `icon_url` | `VARCHAR(255)` | Yes | `NULL` | - | Category UI icon path |
| `display_order` | `INT` | No | `0` | - | Menu visual sorting sequence |
| `is_active` | `BOOLEAN` | No | `TRUE` | - | Soft visibility flag |

---

### 3.8 Table: `products`
- **Purpose:** Core inventory catalogue items with pricing, stock counters, safety labels, and ratings.
- **SRS Traceability:** FR-6, FR-7, FR-8, FR-9, FR-10, FR-32, FR-34, FR-35, NFR-29.

| Column Name | Data Type | Nullable | Default | Constraints | Description |
| :--- | :--- | :---: | :---: | :--- | :--- |
| `product_id` | `SERIAL` / `INT` | No | Auto | **PK** | Product identifier |
| `vendor_id` | `INT` | No | - | **FK** $\to$ `vendors(vendor_id)` ON DELETE RESTRICT | Merchant offering this item |
| `category_id` | `INT` | No | - | **FK** $\to$ `categories(category_id)` ON DELETE RESTRICT | Category classification |
| `name_en` | `VARCHAR(150)` | No | - | - | English item name |
| `name_ar` | `VARCHAR(150)` | No | - | - | Arabic item name |
| `description_en` | `TEXT` | Yes | `NULL` | - | Detailed description (English) |
| `description_ar` | `TEXT` | Yes | `NULL` | - | Detailed description (Arabic) |
| `brand` | `VARCHAR(80)` | Yes | `NULL` | - | Manufacturer / Brand name |
| `price` | `DECIMAL(10,2)` | No | - | `CHECK (price >= 0)` | Base unit sales price |
| `discount_price` | `DECIMAL(10,2)` | Yes | `NULL` | `CHECK (discount_price >= 0)` | Optional promotional sales price |
| `stock_quantity` | `INT` | No | `0` | `CHECK (stock_quantity >= 0)` | Available physical stock units |
| `low_stock_threshold` | `INT` | No | `5` | `CHECK (>= 0)` | Quantity triggering low-stock alert |
| `is_out_of_stock` | `BOOLEAN` | No | `FALSE` | - | Automatic flag set when `stock_quantity = 0` |
| `ingredients` | `TEXT` | Yes | `NULL` | - | Item ingredients list (compliance) |
| `nutrition_info` | `TEXT` | Yes | `NULL` | - | Caloric and macronutrient facts |
| `allergen_info` | `TEXT` | Yes | `NULL` | - | Allergen warnings (peanuts, gluten, dairy) |
| `expiry_date` | `DATE` | Yes | `NULL` | - | Perishable expiration date |
| `primary_image_url` | `VARCHAR(255)` | Yes | `NULL` | - | Main product display photograph |
| `avg_rating` | `DECIMAL(3,2)` | No | `0.00` | `CHECK (avg_rating BETWEEN 0.00 AND 5.00)` | Cached average review rating |
| `total_reviews` | `INT` | No | `0` | `CHECK (>= 0)` | Total number of approved reviews |
| `is_active` | `BOOLEAN` | No | `TRUE` | - | Catalogue visibility toggle |
| `created_at` | `TIMESTAMP` | No | `CURRENT_TIMESTAMP` | - | Product creation timestamp |
| `updated_at` | `TIMESTAMP` | No | `CURRENT_TIMESTAMP` | - | Product last update timestamp |

---

### 3.9 Table: `shopping_carts` & `cart_items`
- **Purpose:** Cross-device persistent shopping carts. Preserves user basket across sessions.
- **SRS Traceability:** FR-11, FR-12, FR-13, FR-14.

#### `shopping_carts`
| Column Name | Data Type | Nullable | Default | Constraints | Description |
| :--- | :--- | :---: | :---: | :--- | :--- |
| `cart_id` | `SERIAL` / `INT` | No | Auto | **PK** | Cart session identifier |
| `user_id` | `INT` | No | - | **FK, UNIQUE** $\to$ `users(user_id)` ON DELETE CASCADE | Exactly 1 active cart per user |
| `created_at` | `TIMESTAMP` | No | `CURRENT_TIMESTAMP` | - | Cart creation date |
| `updated_at` | `TIMESTAMP` | No | `CURRENT_TIMESTAMP` | - | Last modification timestamp |

#### `cart_items`
| Column Name | Data Type | Nullable | Default | Constraints | Description |
| :--- | :--- | :---: | :---: | :--- | :--- |
| `cart_item_id` | `SERIAL` / `INT` | No | Auto | **PK** | Line item entry identifier |
| `cart_id` | `INT` | No | - | **FK** $\to$ `shopping_carts(cart_id)` ON DELETE CASCADE | Parent cart container |
| `product_id` | `INT` | No | - | **FK** $\to$ `products(product_id)` ON DELETE CASCADE | Selected product |
| `quantity` | `INT` | No | `1` | `CHECK (quantity > 0)` | Selected item count |
| `added_at` | `TIMESTAMP` | No | `CURRENT_TIMESTAMP` | - | Timestamp when added |

*Composite Unique Constraint:* `UNIQUE (cart_id, product_id)` ensures a single line per product in a cart.

---

### 3.10 Table: `delivery_time_slots`
- **Purpose:** Manages delivery time windows to prevent courier capacity overbooking.
- **SRS Traceability:** FR-16.

| Column Name | Data Type | Nullable | Default | Constraints | Description |
| :--- | :--- | :---: | :---: | :--- | :--- |
| `slot_id` | `SERIAL` / `INT` | No | Auto | **PK** | Time slot identifier |
| `slot_date` | `DATE` | No | - | - | Scheduled calendar date |
| `start_time` | `TIME` | No | - | - | Window opening time |
| `end_time` | `TIME` | No | - | - | Window closing time |
| `max_orders` | `INT` | No | `20` | `CHECK (max_orders > 0)` | Maximum orders allowed in this slot |
| `current_orders` | `INT` | No | `0` | `CHECK (current_orders >= 0)` | Orders currently booked in this slot |
| `is_active` | `BOOLEAN` | No | `TRUE` | - | Slot operational availability |

*Composite Unique Constraint:* `UNIQUE (slot_date, start_time, end_time)`.

---

### 3.11 Table: `promotions`
- **Purpose:** Promo codes, vouchers, discount rules, validity dates, and usage limits.
- **SRS Traceability:** FR-17, FR-38.

| Column Name | Data Type | Nullable | Default | Constraints | Description |
| :--- | :--- | :---: | :---: | :--- | :--- |
| `promo_id` | `SERIAL` / `INT` | No | Auto | **PK** | Promotion identifier |
| `code` | `VARCHAR(30)` | No | - | **UNIQUE** | Promo code string entered at checkout |
| `discount_type` | `VARCHAR(10)` | No | - | `CHECK IN ('PERCENTAGE', 'FIXED')` | Calculation logic |
| `discount_value` | `DECIMAL(8,2)` | No | - | `CHECK (discount_value > 0)` | Discount amount (% or currency value) |
| `min_order_amount` | `DECIMAL(8,2)` | No | `0.00` | `CHECK (min_order_amount >= 0)` | Minimum cart subtotal required |
| `max_discount_amount`| `DECIMAL(8,2)`| Yes | `NULL` | - | Cap on percentage discounts |
| `start_date` | `DATE` | No | - | - | Promotion start date |
| `end_date` | `DATE` | No | - | - | Promotion expiry date |
| `usage_limit` | `INT` | No | `100` | `CHECK (usage_limit > 0)` | Maximum redemptions allowed |
| `times_used` | `INT` | No | `0` | `CHECK (times_used >= 0)` | Total times applied |
| `is_active` | `BOOLEAN` | No | `TRUE` | - | Active toggle |
| `created_by` | `INT` | Yes | `NULL` | **FK** $\to$ `users(user_id)` ON DELETE SET NULL | Administrator who configured promo |
| `created_at` | `TIMESTAMP` | No | `CURRENT_TIMESTAMP` | - | Record creation date |

---

### 3.12 Table: `orders` & `order_items`
- **Purpose:** Core transaction entities storing finalized order header, financial totals, delivery schedule, and individual purchased items.
- **SRS Traceability:** FR-15 to FR-20, FR-25, FR-27, FR-28, NFR-4, NFR-15.

#### `orders`
| Column Name | Data Type | Nullable | Default | Constraints | Description |
| :--- | :--- | :---: | :---: | :--- | :--- |
| `order_id` | `SERIAL` / `INT` | No | Auto | **PK** | Order internal identifier |
| `order_number` | `VARCHAR(40)` | No | - | **UNIQUE** | Human-readable tracking ID (e.g., `ORD-2026-00891`) |
| `customer_id` | `INT` | No | - | **FK** $\to$ `users(user_id)` ON DELETE RESTRICT | Purchasing customer |
| `vendor_id` | `INT` | No | - | **FK** $\to$ `vendors(vendor_id)` ON DELETE RESTRICT | Fulfilling store/vendor |
| `address_id` | `INT` | No | - | **FK** $\to$ `addresses(address_id)` ON DELETE RESTRICT | Destination delivery address |
| `slot_id` | `INT` | No | - | **FK** $\to$ `delivery_time_slots(slot_id)` ON DELETE RESTRICT | Reserved time slot |
| `promo_id` | `INT` | Yes | `NULL` | **FK** $\to$ `promotions(promo_id)` ON DELETE SET NULL | Applied promo voucher |
| `status` | `VARCHAR(25)` | No | `'Confirmed'` | `CHECK IN ('Confirmed', 'Preparing', 'ReadyForPickup', 'OutForDelivery', 'Delivered', 'Cancelled', 'Rejected')` | Real-time fulfillment state |
| `subtotal` | `DECIMAL(10,2)` | No | - | `CHECK (subtotal >= 0)` | Items gross sum |
| `tax_amount` | `DECIMAL(10,2)` | No | `0.00` | `CHECK (tax_amount >= 0)` | Applicable VAT / taxes |
| `delivery_fee` | `DECIMAL(8,2)` | No | `0.00` | `CHECK (delivery_fee >= 0)` | Shipping charge |
| `discount_amount` | `DECIMAL(8,2)` | No | `0.00` | `CHECK (discount_amount >= 0)` | Applied discount |
| `total_amount` | `DECIMAL(10,2)` | No | - | `CHECK (total_amount >= 0)` | Net payable amount |
| `payment_method` | `VARCHAR(20)` | No | - | `CHECK IN ('CreditCard', 'DebitCard', 'DigitalWallet', 'CashOnDelivery')` | Chosen payment mechanism |
| `payment_status` | `VARCHAR(20)` | No | `'Pending'` | `CHECK IN ('Pending', 'Paid', 'Failed', 'Refunded')` | Payment lifecycle state |
| `cancellation_reason`| `TEXT` | Yes | `NULL` | - | Customer/vendor cancellation explanation |
| `placed_at` | `TIMESTAMP` | No | `CURRENT_TIMESTAMP` | - | Order submission timestamp |
| `delivered_at` | `TIMESTAMP` | Yes | `NULL` | - | Actual handover timestamp |
| `cancelled_at` | `TIMESTAMP` | Yes | `NULL` | - | Cancellation timestamp |

#### `order_items`
| Column Name | Data Type | Nullable | Default | Constraints | Description |
| :--- | :--- | :---: | :---: | :--- | :--- |
| `order_item_id` | `SERIAL` / `INT` | No | Auto | **PK** | Line item identifier |
| `order_id` | `INT` | No | - | **FK** $\to$ `orders(order_id)` ON DELETE CASCADE | Parent order |
| `product_id` | `INT` | No | - | **FK** $\to$ `products(product_id)` ON DELETE RESTRICT | Historical product link |
| `product_name_snapshot` | `VARCHAR(150)` | No | - | - | Item name at time of purchase |
| `unit_price` | `DECIMAL(10,2)` | No | - | `CHECK (unit_price >= 0)` | Unit price at time of purchase |
| `quantity` | `INT` | No | - | `CHECK (quantity > 0)` | Number of units purchased |
| `line_total` | `DECIMAL(10,2)` | No | - | `CHECK (line_total >= 0)` | `unit_price * quantity` |

---

### 3.13 Table: `payments`, `invoices` & `refunds`
- **Purpose:** Financial records handling online payment verification, PCI DSS tokens, electronic invoices, and refund audit trails.
- **SRS Traceability:** FR-20 to FR-24, NFR-7.

#### `payments`
| Column Name | Data Type | Nullable | Default | Constraints | Description |
| :--- | :--- | :---: | :---: | :--- | :--- |
| `payment_id` | `SERIAL` / `INT` | No | Auto | **PK** | Payment transaction identifier |
| `order_id` | `INT` | No | - | **FK, UNIQUE** $\to$ `orders(order_id)` ON DELETE RESTRICT | 1-to-1 link to order |
| `method` | `VARCHAR(20)` | No | - | `CHECK IN ('CreditCard', 'DebitCard', 'DigitalWallet', 'CashOnDelivery')` | Payment channel |
| `amount` | `DECIMAL(10,2)` | No | - | `CHECK (amount >= 0)` | Captured amount |
| `status` | `VARCHAR(20)` | No | `'Pending'` | `CHECK IN ('Pending', 'Success', 'Failed', 'Refunded')` | Transaction state |
| `gateway_name` | `VARCHAR(40)` | Yes | `NULL` | - | Payment provider (e.g., Paymob, Stripe, Fawry) |
| `gateway_transaction_id`| `VARCHAR(100)`| Yes | `NULL` | - | External payment gateway transaction reference |
| `gateway_response_code`| `VARCHAR(50)` | Yes | `NULL` | - | Gateway response code |
| `paid_at` | `TIMESTAMP` | Yes | `NULL` | - | Payment capture timestamp |
| `created_at` | `TIMESTAMP` | No | `CURRENT_TIMESTAMP` | - | Transaction creation timestamp |

#### `invoices`
| Column Name | Data Type | Nullable | Default | Constraints | Description |
| :--- | :--- | :---: | :---: | :--- | :--- |
| `invoice_id` | `SERIAL` / `INT` | No | Auto | **PK** | Invoice record identifier |
| `order_id` | `INT` | No | - | **FK, UNIQUE** $\to$ `orders(order_id)` ON DELETE RESTRICT | 1-to-1 link to billed order |
| `invoice_number`| `VARCHAR(40)` | No | - | **UNIQUE** | Formal tax invoice reference (e.g., `INV-2026-00412`) |
| `subtotal` | `DECIMAL(10,2)` | No | - | - | Gross sum |
| `tax_amount` | `DECIMAL(10,2)` | No | - | - | Applicable tax |
| `delivery_fee`| `DECIMAL(8,2)` | No | - | - | Delivery fee |
| `total_amount` | `DECIMAL(10,2)` | No | - | - | Total invoiced amount |
| `pdf_url` | `VARCHAR(255)` | Yes | `NULL` | - | Stored downloadable PDF invoice file URL |
| `issued_at` | `TIMESTAMP` | No | `CURRENT_TIMESTAMP` | - | Official date of issuance |

#### `refunds`
| Column Name | Data Type | Nullable | Default | Constraints | Description |
| :--- | :--- | :---: | :---: | :--- | :--- |
| `refund_id` | `SERIAL` / `INT` | No | Auto | **PK** | Refund record identifier |
| `payment_id` | `INT` | No | - | **FK** $\to$ `payments(payment_id)` ON DELETE RESTRICT | Associated initial payment |
| `order_id` | `INT` | No | - | **FK** $\to$ `orders(order_id)` ON DELETE RESTRICT | Associated cancelled order |
| `amount` | `DECIMAL(10,2)` | No | - | `CHECK (amount > 0)` | Disbursed refund amount |
| `reason` | `TEXT` | No | - | - | Cancellation / return explanation |
| `status` | `VARCHAR(20)` | No | `'Pending'` | `CHECK IN ('Pending', 'Completed', 'Failed')` | Gateway refund status |
| `gateway_refund_id` | `VARCHAR(100)` | Yes | `NULL` | - | Third-party payment gateway reversal ID |
| `processed_by` | `INT` | Yes | `NULL` | **FK** $\to$ `users(user_id)` ON DELETE SET NULL | Authorizing administrator |
| `created_at` | `TIMESTAMP` | No | `CURRENT_TIMESTAMP` | - | Refund request date |
| `completed_at` | `TIMESTAMP` | Yes | `NULL` | - | Settlement timestamp |

---

### 3.14 Table: `deliveries`
- **Purpose:** Manages dispatch logistics, courier assignment, live coordinates, and estimated arrival times (ETA).
- **SRS Traceability:** FR-29, FR-30, FR-31.

| Column Name | Data Type | Nullable | Default | Constraints | Description |
| :--- | :--- | :---: | :---: | :--- | :--- |
| `delivery_id` | `SERIAL` / `INT` | No | Auto | **PK** | Delivery trip identifier |
| `order_id` | `INT` | No | - | **FK, UNIQUE** $\to$ `orders(order_id)` ON DELETE RESTRICT | 1-to-1 link to order |
| `delivery_agent_id`| `INT` | No | - | **FK** $\to$ `delivery_agents(agent_id)` ON DELETE RESTRICT | Assigned courier |
| `assigned_by` | `INT` | Yes | `NULL` | **FK** $\to$ `users(user_id)` ON DELETE SET NULL | Dispatching administrator |
| `status` | `VARCHAR(25)` | No | `'Assigned'` | `CHECK IN ('Assigned', 'PickedUp', 'OutForDelivery', 'Delivered', 'Failed')` | Dispatch progression state |
| `assigned_at` | `TIMESTAMP` | No | `CURRENT_TIMESTAMP` | - | Courier dispatch timestamp |
| `picked_up_at` | `TIMESTAMP` | Yes | `NULL` | - | Merchant collection timestamp |
| `delivered_at` | `TIMESTAMP` | Yes | `NULL` | - | Final customer handover timestamp |
| `current_latitude`| `DECIMAL(9,6)`| Yes | `NULL` | - | Real-time GPS latitude of courier |
| `current_longitude`| `DECIMAL(9,6)`| Yes | `NULL` | - | Real-time GPS longitude of courier |
| `estimated_arrival_time`| `TIMESTAMP`| Yes | `NULL` | - | Calculated ETA |
| `delivery_notes`| `TEXT` | Yes | `NULL` | - | Special gate/delivery instructions |

---

### 3.15 Table: `support_tickets` & `ticket_responses`
- **Purpose:** Manages customer complaints, inquiries, and order incident reporting (damaged, missing, or expired items).
- **SRS Traceability:** FR-40, FR-41.

#### `support_tickets`
| Column Name | Data Type | Nullable | Default | Constraints | Description |
| :--- | :--- | :---: | :---: | :--- | :--- |
| `ticket_id` | `SERIAL` / `INT` | No | Auto | **PK** | Support ticket identifier |
| `ticket_number` | `VARCHAR(40)` | No | - | **UNIQUE** | Formatted ticket number (e.g., `TCK-2026-00129`) |
| `user_id` | `INT` | No | - | **FK** $\to$ `users(user_id)` ON DELETE CASCADE | Initiating customer |
| `order_id` | `INT` | Yes | `NULL` | **FK** $\to$ `orders(order_id)` ON DELETE SET NULL | Disputed order (if applicable) |
| `ticket_type` | `VARCHAR(20)` | No | - | `CHECK IN ('Complaint', 'Inquiry', 'OrderIssue')` | Nature of ticket |
| `issue_category`| `VARCHAR(30)` | No | - | `CHECK IN ('MissingItem', 'DamagedItem', 'ExpiredItem', 'LateDelivery', 'PaymentIssue', 'General')` | Issue classification |
| `subject` | `VARCHAR(150)` | No | - | - | Ticket subject headline |
| `description` | `TEXT` | No | - | - | Detailed description of the problem |
| `status` | `VARCHAR(20)` | No | `'Open'` | `CHECK IN ('Open', 'InProgress', 'Resolved', 'Closed')` | Ticket lifecycle status |
| `priority` | `VARCHAR(15)` | No | `'Medium'` | `CHECK IN ('Low', 'Medium', 'High', 'Urgent')` | Severity level |
| `assigned_to` | `INT` | Yes | `NULL` | **FK** $\to$ `users(user_id)` ON DELETE SET NULL | Administrator / agent investigating |
| `created_at` | `TIMESTAMP` | No | `CURRENT_TIMESTAMP` | - | Submission date |
| `resolved_at` | `TIMESTAMP` | Yes | `NULL` | - | Resolution timestamp |

#### `ticket_responses`
| Column Name | Data Type | Nullable | Default | Constraints | Description |
| :--- | :--- | :---: | :---: | :--- | :--- |
| `response_id` | `SERIAL` / `INT` | No | Auto | **PK** | Message identifier |
| `ticket_id` | `INT` | No | - | **FK** $\to$ `support_tickets(ticket_id)` ON DELETE CASCADE | Parent ticket |
| `responder_id` | `INT` | No | - | **FK** $\to$ `users(user_id)` ON DELETE RESTRICT | User or staff member replying |
| `response_text`| `TEXT` | No | - | - | Message body |
| `is_internal_note`| `BOOLEAN` | No | `FALSE` | - | Flags staff-only internal discussion |
| `created_at` | `TIMESTAMP` | No | `CURRENT_TIMESTAMP` | - | Timestamp of message |

---

## 4. Database Normalization Analysis
The database design adheres strictly to relational normalization principles:

1. **First Normal Form (1NF):**
   - All attributes contain only atomic values.
   - Repeating groups are eliminated through dedicated relation tables (e.g., `cart_items`, `order_items`, `addresses`, `product_images`).
   - Every table possesses an unambiguous primary key.

2. **Second Normal Form (2NF):**
   - The schema is in 1NF.
   - Every non-key attribute is fully functionally dependent on the primary key. In composite-key and linking tables (such as `cart_items` and `order_items`), attributes like `quantity` and `unit_price` depend entirely on the primary key, avoiding partial dependencies.

3. **Third Normal Form (3NF):**
   - The schema is in 2NF.
   - There are no transitive dependencies between non-key attributes. For instance, customer address details are decoupled from `orders` into `addresses`, vendor profile attributes are decoupled from `products` into `vendors`, and category names are normalized in `categories`. Historical pricing snapshots (`unit_price` in `order_items`) are intentionally kept for financial immutability.

---

## 5. Indexing and Query Performance Strategy
In compliance with performance benchmarks **NFR-1** (< 3 seconds page loads) and **NFR-2** (< 2 seconds search response), the following indexes are established:

1. **High-Frequency Lookups:**
   - `users(email)` and `users(phone)`: Unique B-Tree indexes for sub-millisecond login credential matching.
   - `orders(order_number)`: Instant tracking lookup.
   - `promotions(code)`: Instant promo code validation during checkout.

2. **Search and Filtering (FR-7, FR-8):**
   - `products(name_en)` and `products(name_ar)`: Fast text search lookups.
   - `products(category_id)`: Quick category browsing and filtering.
   - Composite index `products(is_out_of_stock, stock_quantity)`: Fast filtering of in-stock items.
   - `products(price)` and `products(avg_rating)`: Rapid sorting operations.

3. **Join Optimization:**
   - Foreign key indexes on `order_items(order_id)`, `cart_items(cart_id)`, `deliveries(delivery_agent_id)`, and `support_tickets(user_id)` accelerate join queries and prevent full table scans under high concurrent traffic.

---

## 6. Security, Compliance, and Integrity Rules
- **Encrypted Credentials (NFR-6):** Passwords are encrypted with bcrypt before being written to `users.password_hash`.
- **PCI DSS Zero-Storage Policy (NFR-7):** Card numbers (PANs) and security codes (CVVs) are handled exclusively by third-party PCI-compliant payment gateways. The database records only gateway response codes and settlement transaction tokens.
- **Referential Integrity Constraints:** Critical transactional records (such as completed `orders`, `payments`, and `order_items`) use `ON DELETE RESTRICT` to preserve financial audit history. User deletion sets status to `Deleted` (soft delete) or cascades non-financial personal data in accordance with Egypt Personal Data Protection Law No. 151 of 2020.
- **Stock Integrity (FR-34, FR-35):** Check constraints `CHECK (stock_quantity >= 0)` prevent negative inventory states. Database triggers automatically mark `is_out_of_stock = TRUE` when quantity drops to zero.
