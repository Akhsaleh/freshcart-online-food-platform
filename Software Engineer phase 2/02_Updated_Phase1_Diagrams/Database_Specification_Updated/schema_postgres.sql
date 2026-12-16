-- ============================================================================
-- Online Food Shopping Platform - Relational Database Schema (DDL)
-- Target RDBMS: PostgreSQL 14+ / ANSI SQL Compatible
-- Based on IEEE 830 SRS Version 1.0 (Phase 1)
-- ============================================================================

-- Drop tables if re-running (in reverse dependency order)
DROP TABLE IF EXISTS audit_logs CASCADE;
DROP TABLE IF EXISTS ticket_responses CASCADE;
DROP TABLE IF EXISTS support_tickets CASCADE;
DROP TABLE IF EXISTS refunds CASCADE;
DROP TABLE IF EXISTS deliveries CASCADE;
DROP TABLE IF EXISTS invoices CASCADE;
DROP TABLE IF EXISTS payments CASCADE;
DROP TABLE IF EXISTS order_items CASCADE;
DROP TABLE IF EXISTS orders CASCADE;
DROP TABLE IF EXISTS cart_items CASCADE;
DROP TABLE IF EXISTS shopping_carts CASCADE;
DROP TABLE IF EXISTS product_reviews CASCADE;
DROP TABLE IF EXISTS product_images CASCADE;
DROP TABLE IF EXISTS products CASCADE;
DROP TABLE IF EXISTS categories CASCADE;
DROP TABLE IF EXISTS promotions CASCADE;
DROP TABLE IF EXISTS delivery_time_slots CASCADE;
DROP TABLE IF EXISTS addresses CASCADE;
DROP TABLE IF EXISTS notifications CASCADE;
DROP TABLE IF EXISTS verification_codes CASCADE;
DROP TABLE IF EXISTS delivery_agents CASCADE;
DROP TABLE IF EXISTS vendors CASCADE;
DROP TABLE IF EXISTS customers CASCADE;
DROP TABLE IF EXISTS users CASCADE;

-- ----------------------------------------------------------------------------
-- 1. USERS & AUTHENTICATION (FR-1, FR-2, FR-3, FR-4, FR-5, NFR-6, NFR-8, NFR-9)
-- ----------------------------------------------------------------------------
CREATE TABLE users (
    user_id SERIAL PRIMARY KEY,
    full_name VARCHAR(100) NOT NULL,
    email VARCHAR(100) NOT NULL UNIQUE,
    phone VARCHAR(20) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    role VARCHAR(20) NOT NULL CHECK (role IN ('Customer', 'Vendor', 'DeliveryAgent', 'Administrator')),
    preferred_language VARCHAR(5) NOT NULL DEFAULT 'en' CHECK (preferred_language IN ('en', 'ar')),
    status VARCHAR(20) NOT NULL DEFAULT 'Active' CHECK (status IN ('Pending', 'Active', 'Suspended', 'Deleted')),
    is_verified BOOLEAN NOT NULL DEFAULT FALSE,
    failed_login_attempts INT NOT NULL DEFAULT 0,
    locked_until TIMESTAMP NULL,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_users_email ON users(email);
CREATE INDEX idx_users_phone ON users(phone);
CREATE INDEX idx_users_role ON users(role);

-- Specialized Customer Profile (FR-5, NFR-30)
CREATE TABLE customers (
    customer_id INT PRIMARY KEY REFERENCES users(user_id) ON DELETE CASCADE,
    consent_given_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- Specialized Vendor Profile (FR-32, FR-33, FR-35)
CREATE TABLE vendors (
    vendor_id INT PRIMARY KEY REFERENCES users(user_id) ON DELETE CASCADE,
    store_name VARCHAR(120) NOT NULL,
    store_description TEXT NULL,
    store_logo_url VARCHAR(255) NULL,
    business_license_no VARCHAR(50) NULL,
    rating DECIMAL(3,2) NOT NULL DEFAULT 5.00 CHECK (rating BETWEEN 1.00 AND 5.00),
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- Specialized Delivery Agent Profile (FR-29, FR-30, FR-31)
CREATE TABLE delivery_agents (
    agent_id INT PRIMARY KEY REFERENCES users(user_id) ON DELETE CASCADE,
    vehicle_type VARCHAR(30) NOT NULL CHECK (vehicle_type IN ('Motorcycle', 'Bicycle', 'Car', 'Van')),
    license_plate VARCHAR(20) NULL,
    current_latitude DECIMAL(9,6) NULL,
    current_longitude DECIMAL(9,6) NULL,
    is_available BOOLEAN NOT NULL DEFAULT TRUE,
    active_deliveries_count INT NOT NULL DEFAULT 0
);

-- Verification Codes / OTPs (FR-2, FR-4)
CREATE TABLE verification_codes (
    code_id SERIAL PRIMARY KEY,
    user_id INT NOT NULL REFERENCES users(user_id) ON DELETE CASCADE,
    code_hash VARCHAR(255) NOT NULL,
    channel VARCHAR(10) NOT NULL CHECK (channel IN ('SMS', 'Email')),
    purpose VARCHAR(30) NOT NULL CHECK (purpose IN ('REGISTRATION_VERIFY', 'PASSWORD_RESET')),
    expires_at TIMESTAMP NOT NULL,
    used_at TIMESTAMP NULL,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_verification_user_purpose ON verification_codes(user_id, purpose);

-- Customer Delivery Addresses (FR-5, FR-15)
CREATE TABLE addresses (
    address_id SERIAL PRIMARY KEY,
    user_id INT NOT NULL REFERENCES users(user_id) ON DELETE CASCADE,
    label VARCHAR(30) NOT NULL DEFAULT 'Home', -- e.g., 'Home', 'Work', 'Other'
    street VARCHAR(150) NOT NULL,
    building_no VARCHAR(30) NULL,
    floor_no VARCHAR(20) NULL,
    apartment_no VARCHAR(20) NULL,
    city VARCHAR(50) NOT NULL,
    state VARCHAR(50) NULL,
    postal_code VARCHAR(20) NULL,
    latitude DECIMAL(9,6) NULL,
    longitude DECIMAL(9,6) NULL,
    is_default BOOLEAN NOT NULL DEFAULT FALSE,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_addresses_user ON addresses(user_id);

-- System Notifications (FR-26, FR-31, FR-35)
CREATE TABLE notifications (
    notification_id SERIAL PRIMARY KEY,
    user_id INT NOT NULL REFERENCES users(user_id) ON DELETE CASCADE,
    channel VARCHAR(10) NOT NULL CHECK (channel IN ('SMS', 'Email', 'Push')),
    notification_type VARCHAR(40) NOT NULL,
    title VARCHAR(150) NOT NULL,
    message TEXT NOT NULL,
    is_read BOOLEAN NOT NULL DEFAULT FALSE,
    sent_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_notifications_user ON notifications(user_id, is_read);

-- ----------------------------------------------------------------------------
-- 2. CATALOGUE & INVENTORY MANAGEMENT (FR-6, FR-7, FR-8, FR-9, FR-10, FR-32, FR-34, FR-35, NFR-29)
-- ----------------------------------------------------------------------------
CREATE TABLE categories (
    category_id SERIAL PRIMARY KEY,
    parent_id INT NULL REFERENCES categories(category_id) ON DELETE SET NULL,
    name_en VARCHAR(100) NOT NULL,
    name_ar VARCHAR(100) NOT NULL,
    icon_url VARCHAR(255) NULL,
    display_order INT NOT NULL DEFAULT 0,
    is_active BOOLEAN NOT NULL DEFAULT TRUE
);

CREATE TABLE products (
    product_id SERIAL PRIMARY KEY,
    vendor_id INT NOT NULL REFERENCES vendors(vendor_id) ON DELETE RESTRICT,
    category_id INT NOT NULL REFERENCES categories(category_id) ON DELETE RESTRICT,
    name_en VARCHAR(150) NOT NULL,
    name_ar VARCHAR(150) NOT NULL,
    description_en TEXT NULL,
    description_ar TEXT NULL,
    brand VARCHAR(80) NULL,
    price DECIMAL(10,2) NOT NULL CHECK (price >= 0),
    discount_price DECIMAL(10,2) NULL CHECK (discount_price IS NULL OR discount_price >= 0),
    stock_quantity INT NOT NULL DEFAULT 0 CHECK (stock_quantity >= 0),
    low_stock_threshold INT NOT NULL DEFAULT 5 CHECK (low_stock_threshold >= 0),
    is_out_of_stock BOOLEAN NOT NULL DEFAULT FALSE,
    ingredients TEXT NULL,
    nutrition_info TEXT NULL,
    allergen_info TEXT NULL,
    expiry_date DATE NULL,
    primary_image_url VARCHAR(255) NULL,
    avg_rating DECIMAL(3,2) NOT NULL DEFAULT 0.00 CHECK (avg_rating BETWEEN 0.00 AND 5.00),
    total_reviews INT NOT NULL DEFAULT 0,
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_products_vendor ON products(vendor_id);
CREATE INDEX idx_products_category ON products(category_id);
CREATE INDEX idx_products_name_en ON products(name_en);
CREATE INDEX idx_products_name_ar ON products(name_ar);
CREATE INDEX idx_products_price ON products(price);
CREATE INDEX idx_products_rating ON products(avg_rating);
CREATE INDEX idx_products_stock ON products(is_out_of_stock, stock_quantity);

CREATE TABLE product_images (
    image_id SERIAL PRIMARY KEY,
    product_id INT NOT NULL REFERENCES products(product_id) ON DELETE CASCADE,
    image_url VARCHAR(255) NOT NULL,
    display_order INT NOT NULL DEFAULT 0
);

-- ----------------------------------------------------------------------------
-- 3. SHOPPING CART (FR-11, FR-12, FR-13, FR-14)
-- ----------------------------------------------------------------------------
CREATE TABLE shopping_carts (
    cart_id SERIAL PRIMARY KEY,
    user_id INT NOT NULL UNIQUE REFERENCES users(user_id) ON DELETE CASCADE,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE cart_items (
    cart_item_id SERIAL PRIMARY KEY,
    cart_id INT NOT NULL REFERENCES shopping_carts(cart_id) ON DELETE CASCADE,
    product_id INT NOT NULL REFERENCES products(product_id) ON DELETE CASCADE,
    quantity INT NOT NULL DEFAULT 1 CHECK (quantity > 0),
    added_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT uq_cart_product UNIQUE (cart_id, product_id)
);

CREATE INDEX idx_cart_items_cart ON cart_items(cart_id);

-- ----------------------------------------------------------------------------
-- 4. DELIVERY SLOTS & PROMOTIONS (FR-16, FR-17, FR-38)
-- ----------------------------------------------------------------------------
CREATE TABLE delivery_time_slots (
    slot_id SERIAL PRIMARY KEY,
    slot_date DATE NOT NULL,
    start_time TIME NOT NULL,
    end_time TIME NOT NULL,
    max_orders INT NOT NULL DEFAULT 20 CHECK (max_orders > 0),
    current_orders INT NOT NULL DEFAULT 0 CHECK (current_orders >= 0),
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    CONSTRAINT uq_date_slot UNIQUE (slot_date, start_time, end_time)
);

CREATE TABLE promotions (
    promo_id SERIAL PRIMARY KEY,
    code VARCHAR(30) NOT NULL UNIQUE,
    discount_type VARCHAR(10) NOT NULL CHECK (discount_type IN ('PERCENTAGE', 'FIXED')),
    discount_value DECIMAL(8,2) NOT NULL CHECK (discount_value > 0),
    min_order_amount DECIMAL(8,2) NOT NULL DEFAULT 0.00 CHECK (min_order_amount >= 0),
    max_discount_amount DECIMAL(8,2) NULL,
    start_date DATE NOT NULL,
    end_date DATE NOT NULL,
    usage_limit INT NOT NULL DEFAULT 100 CHECK (usage_limit > 0),
    times_used INT NOT NULL DEFAULT 0,
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    created_by INT NULL REFERENCES users(user_id) ON DELETE SET NULL,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- ----------------------------------------------------------------------------
-- 5. ORDERS & CHECKOUT (FR-15, FR-18, FR-19, FR-20, FR-25, FR-27, FR-28)
-- ----------------------------------------------------------------------------
CREATE TABLE orders (
    order_id SERIAL PRIMARY KEY,
    order_number VARCHAR(40) NOT NULL UNIQUE,
    customer_id INT NOT NULL REFERENCES users(user_id) ON DELETE RESTRICT,
    vendor_id INT NOT NULL REFERENCES vendors(vendor_id) ON DELETE RESTRICT,
    address_id INT NOT NULL REFERENCES addresses(address_id) ON DELETE RESTRICT,
    slot_id INT NOT NULL REFERENCES delivery_time_slots(slot_id) ON DELETE RESTRICT,
    promo_id INT NULL REFERENCES promotions(promo_id) ON DELETE SET NULL,
    status VARCHAR(25) NOT NULL DEFAULT 'Confirmed' CHECK (
        status IN ('Confirmed', 'Preparing', 'ReadyForPickup', 'OutForDelivery', 'Delivered', 'Cancelled', 'Rejected')
    ),
    subtotal DECIMAL(10,2) NOT NULL CHECK (subtotal >= 0),
    tax_amount DECIMAL(10,2) NOT NULL DEFAULT 0.00 CHECK (tax_amount >= 0),
    delivery_fee DECIMAL(8,2) NOT NULL DEFAULT 0.00 CHECK (delivery_fee >= 0),
    discount_amount DECIMAL(8,2) NOT NULL DEFAULT 0.00 CHECK (discount_amount >= 0),
    total_amount DECIMAL(10,2) NOT NULL CHECK (total_amount >= 0),
    payment_method VARCHAR(20) NOT NULL CHECK (payment_method IN ('CreditCard', 'DebitCard', 'DigitalWallet', 'CashOnDelivery')),
    payment_status VARCHAR(20) NOT NULL DEFAULT 'Pending' CHECK (payment_status IN ('Pending', 'Paid', 'Failed', 'Refunded')),
    cancellation_reason TEXT NULL,
    placed_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    delivered_at TIMESTAMP NULL,
    cancelled_at TIMESTAMP NULL
);

CREATE INDEX idx_orders_customer ON orders(customer_id);
CREATE INDEX idx_orders_vendor ON orders(vendor_id);
CREATE INDEX idx_orders_status ON orders(status);
CREATE INDEX idx_orders_placed_at ON orders(placed_at);

CREATE TABLE order_items (
    order_item_id SERIAL PRIMARY KEY,
    order_id INT NOT NULL REFERENCES orders(order_id) ON DELETE CASCADE,
    product_id INT NOT NULL REFERENCES products(product_id) ON DELETE RESTRICT,
    product_name_snapshot VARCHAR(150) NOT NULL,
    unit_price DECIMAL(10,2) NOT NULL CHECK (unit_price >= 0),
    quantity INT NOT NULL CHECK (quantity > 0),
    line_total DECIMAL(10,2) NOT NULL CHECK (line_total >= 0)
);

CREATE INDEX idx_order_items_order ON order_items(order_id);

-- Product Ratings & Reviews (FR-10)
CREATE TABLE product_reviews (
    review_id SERIAL PRIMARY KEY,
    product_id INT NOT NULL REFERENCES products(product_id) ON DELETE CASCADE,
    user_id INT NOT NULL REFERENCES users(user_id) ON DELETE CASCADE,
    order_id INT NOT NULL REFERENCES orders(order_id) ON DELETE CASCADE,
    rating INT NOT NULL CHECK (rating BETWEEN 1 AND 5),
    comment TEXT NULL,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT uq_user_product_order UNIQUE (product_id, user_id, order_id)
);

-- ----------------------------------------------------------------------------
-- 6. PAYMENTS, INVOICES & REFUNDS (FR-20, FR-21, FR-22, FR-23, FR-24, NFR-7)
-- ----------------------------------------------------------------------------
CREATE TABLE payments (
    payment_id SERIAL PRIMARY KEY,
    order_id INT NOT NULL UNIQUE REFERENCES orders(order_id) ON DELETE RESTRICT,
    method VARCHAR(20) NOT NULL CHECK (method IN ('CreditCard', 'DebitCard', 'DigitalWallet', 'CashOnDelivery')),
    amount DECIMAL(10,2) NOT NULL CHECK (amount >= 0),
    status VARCHAR(20) NOT NULL DEFAULT 'Pending' CHECK (status IN ('Pending', 'Success', 'Failed', 'Refunded')),
    gateway_name VARCHAR(40) NULL,
    gateway_transaction_id VARCHAR(100) NULL,
    gateway_response_code VARCHAR(50) NULL,
    paid_at TIMESTAMP NULL,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_payments_gateway_tx ON payments(gateway_transaction_id);

CREATE TABLE invoices (
    invoice_id SERIAL PRIMARY KEY,
    order_id INT NOT NULL UNIQUE REFERENCES orders(order_id) ON DELETE RESTRICT,
    invoice_number VARCHAR(40) NOT NULL UNIQUE,
    subtotal DECIMAL(10,2) NOT NULL,
    tax_amount DECIMAL(10,2) NOT NULL,
    delivery_fee DECIMAL(8,2) NOT NULL,
    total_amount DECIMAL(10,2) NOT NULL,
    pdf_url VARCHAR(255) NULL,
    issued_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE refunds (
    refund_id SERIAL PRIMARY KEY,
    payment_id INT NOT NULL REFERENCES payments(payment_id) ON DELETE RESTRICT,
    order_id INT NOT NULL REFERENCES orders(order_id) ON DELETE RESTRICT,
    amount DECIMAL(10,2) NOT NULL CHECK (amount > 0),
    reason TEXT NOT NULL,
    status VARCHAR(20) NOT NULL DEFAULT 'Pending' CHECK (status IN ('Pending', 'Completed', 'Failed')),
    gateway_refund_id VARCHAR(100) NULL,
    processed_by INT NULL REFERENCES users(user_id) ON DELETE SET NULL,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    completed_at TIMESTAMP NULL
);

-- ----------------------------------------------------------------------------
-- 7. DELIVERIES (FR-29, FR-30, FR-31)
-- ----------------------------------------------------------------------------
CREATE TABLE deliveries (
    delivery_id SERIAL PRIMARY KEY,
    order_id INT NOT NULL UNIQUE REFERENCES orders(order_id) ON DELETE RESTRICT,
    delivery_agent_id INT NOT NULL REFERENCES delivery_agents(agent_id) ON DELETE RESTRICT,
    assigned_by INT NULL REFERENCES users(user_id) ON DELETE SET NULL,
    status VARCHAR(25) NOT NULL DEFAULT 'Assigned' CHECK (
        status IN ('Assigned', 'PickedUp', 'OutForDelivery', 'Delivered', 'Failed')
    ),
    assigned_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    picked_up_at TIMESTAMP NULL,
    delivered_at TIMESTAMP NULL,
    current_latitude DECIMAL(9,6) NULL,
    current_longitude DECIMAL(9,6) NULL,
    estimated_arrival_time TIMESTAMP NULL,
    delivery_notes TEXT NULL
);

CREATE INDEX idx_deliveries_agent ON deliveries(delivery_agent_id);
CREATE INDEX idx_deliveries_status ON deliveries(status);

-- ----------------------------------------------------------------------------
-- 8. CUSTOMER SUPPORT (FR-40, FR-41)
-- ----------------------------------------------------------------------------
CREATE TABLE support_tickets (
    ticket_id SERIAL PRIMARY KEY,
    ticket_number VARCHAR(40) NOT NULL UNIQUE,
    user_id INT NOT NULL REFERENCES users(user_id) ON DELETE CASCADE,
    order_id INT NULL REFERENCES orders(order_id) ON DELETE SET NULL,
    ticket_type VARCHAR(20) NOT NULL CHECK (ticket_type IN ('Complaint', 'Inquiry', 'OrderIssue')),
    issue_category VARCHAR(30) NOT NULL CHECK (
        issue_category IN ('MissingItem', 'DamagedItem', 'ExpiredItem', 'LateDelivery', 'PaymentIssue', 'General')
    ),
    subject VARCHAR(150) NOT NULL,
    description TEXT NOT NULL,
    status VARCHAR(20) NOT NULL DEFAULT 'Open' CHECK (status IN ('Open', 'InProgress', 'Resolved', 'Closed')),
    priority VARCHAR(15) NOT NULL DEFAULT 'Medium' CHECK (priority IN ('Low', 'Medium', 'High', 'Urgent')),
    assigned_to INT NULL REFERENCES users(user_id) ON DELETE SET NULL,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    resolved_at TIMESTAMP NULL
);

CREATE INDEX idx_support_tickets_user ON support_tickets(user_id);
CREATE INDEX idx_support_tickets_order ON support_tickets(order_id);
CREATE INDEX idx_support_tickets_status ON support_tickets(status);

CREATE TABLE ticket_responses (
    response_id SERIAL PRIMARY KEY,
    ticket_id INT NOT NULL REFERENCES support_tickets(ticket_id) ON DELETE CASCADE,
    responder_id INT NOT NULL REFERENCES users(user_id) ON DELETE RESTRICT,
    response_text TEXT NOT NULL,
    is_internal_note BOOLEAN NOT NULL DEFAULT FALSE,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- ----------------------------------------------------------------------------
-- 9. AUDIT LOGS (NFR-27)
-- ----------------------------------------------------------------------------
CREATE TABLE audit_logs (
    log_id SERIAL PRIMARY KEY,
    user_id INT NULL REFERENCES users(user_id) ON DELETE SET NULL,
    action VARCHAR(50) NOT NULL,
    entity_name VARCHAR(50) NOT NULL,
    entity_id INT NULL,
    ip_address VARCHAR(45) NULL,
    user_agent TEXT NULL,
    details TEXT NULL,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_audit_logs_user ON audit_logs(user_id);
CREATE INDEX idx_audit_logs_entity ON audit_logs(entity_name, entity_id);

-- ============================================================================
-- INITIAL SEED DATA (Lookups, Admin, Categories)
-- ============================================================================
INSERT INTO categories (name_en, name_ar, icon_url, display_order, is_active) VALUES
('Fruits & Vegetables', 'فواكه وخضروات', '/icons/fruits.png', 1, TRUE),
('Dairy & Eggs', 'منتجات الألبان والبيض', '/icons/dairy.png', 2, TRUE),
('Bakery', 'مخبوزات', '/icons/bakery.png', 3, TRUE),
('Beverages', 'مشروبات', '/icons/beverages.png', 4, TRUE),
('Meat & Poultry', 'لحوم ودواجن', '/icons/meat.png', 5, TRUE),
('Pantry & Groceries', 'سلع تموينية وبقالة', '/icons/pantry.png', 6, TRUE);
