# Updated Database Specifications (v2.0 — All 24 Tables, 3NF)
## FreshCart Online Food Shopping Platform
**Phase 1 Gap Fixed:** Phase 1's `ERD_Relational_Schema.png` visually displayed only 17 of the 24 tables in `schema.sql`. Phase 2's **`ERD_Relational_Schema_v2.png`** renders **all 24 tables** cleanly organized into 4 architectural bands with explicit PK/FK/UQ badges and cardinalities, accompanied by synchronized PostgreSQL (`schema_postgres.sql`) and SQLite (`schema_sqlite.sql`) DDL scripts.

## Complete 24-Table Inventory
| Band | Tables | Count | Purpose |
| :--- | :--- | :---: | :--- |
| **1. Users & Auth** | `users`, `customers`, `vendors`, `delivery_agents`, `verification_codes`, `addresses`, `notifications` | 7 | Unified RBAC authentication, role profiles, OTPs, addresses, Observer alerts |
| **2. Catalogue & Cart** | `categories`, `products`, `product_images`, `product_reviews`, `shopping_carts`, `cart_items` | 6 | Bilingual EN/AR taxonomy, nutrition/allergens, images, verified reviews, persistent carts |
| **3. Orders & Finance** | `delivery_time_slots`, `promotions`, `orders`, `order_items`, `payments`, `invoices`, `refunds` | 7 | Time-slot capacity, coupons, transactional orders, tokenized payments, VAT invoices, refunds |
| **4. Logistics & Support** | `deliveries`, `support_tickets`, `ticket_responses`, `audit_logs` | 4 | Courier dispatch/GPS/ETA, support ticketing & admin replies, security audit trail |
| **Total** | **24 Tables** | **24** | **100% Third Normal Form (3NF)** |

## 3NF Normalization Verification
- **1NF:** All columns hold atomic scalar values (no repeating groups or comma-separated lists; images and order items live in child tables `product_images` and `order_items`).
- **2NF:** All non-key columns depend on the entire primary key (`user_id`, `product_id`, `order_id`, etc.), with composite uniqueness enforced via `UNIQUE` constraints (`uq_cart_product`, `uq_user_product_order`).
- **3NF:** Zero transitive dependencies — e.g., `order_items` snapshots `product_name_snapshot` and `unit_price` at purchase time for historical accuracy while category/vendor metadata remain normalized in `categories` and `vendors`.
