"""Idempotent database seed & local SVG food product artwork generator."""

from __future__ import annotations

import os
from datetime import date, datetime, timedelta
from typing import Dict, List, Tuple

import bcrypt

from app.patterns.singleton import DatabaseManager


def hash_password(raw_password: str) -> str:
    """Hash password with salted bcrypt (NFR-6)."""
    return bcrypt.hashpw(raw_password.encode("utf-8"), bcrypt.gensalt(rounds=10)).decode("utf-8")


def _generate_product_svgs(img_dir: str) -> None:
    os.makedirs(img_dir, exist_ok=True)
    artworks: Dict[str, Tuple[str, str, str, str]] = {
        "tomatoes.svg": ("#FFF5F5", "#E53E3E", "Organic Tomatoes", "Fresh Nile Harvest"),
        "avocado.svg": ("#F0FFF4", "#2F855A", "Hass Avocados", "Rich & Creamy"),
        "milk.svg": ("#EBF8FF", "#2B6CB0", "Fresh Whole Milk", "Pasteurized 1L"),
        "eggs.svg": ("#FFFFF0", "#B7791F", "Free-Range Eggs", "Pack of 12"),
        "feta.svg": ("#F7FAFC", "#2C5282", "White Feta Cheese", "Traditional Brine"),
        "sourdough.svg": ("#FFFAF0", "#C05621", "Sourdough Loaf", "Artisan Baked"),
        "croissant.svg": ("#FEFCBF", "#975A16", "Butter Croissant", "French Layering"),
        "orange_juice.svg": ("#FFFAF0", "#DD6B20", "Cold-Pressed OJ", "100% Valencia"),
        "arabica_coffee.svg": ("#FAF5FF", "#553C9A", "Arabica Roast", "Dark Ground 250g"),
        "chicken.svg": ("#FFF5F7", "#B83280", "Chicken Breast", "Antibiotic-Free"),
        "beef.svg": ("#FFF5F5", "#9B2C2C", "Lean Beef Mince", "Grass-Fed 500g"),
        "olive_oil.svg": ("#F0FFF4", "#276749", "Extra Virgin Oil", "Sinai Cold Press"),
        "honey.svg": ("#FEFCBF", "#B7791F", "Sidr Raw Honey", "Mountain Nectar"),
        "pasta.svg": ("#FFFAF0", "#D69E2E", "Artisan Fusilli", "100% Durum Wheat"),
    }
    for filename, (bg, fg, title, subtitle) in artworks.items():
        svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 280" width="400" height="280">
  <defs>
    <linearGradient id="g" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="{bg}"/>
      <stop offset="100%" stop-color="#FFFFFF"/>
    </linearGradient>
  </defs>
  <rect width="400" height="280" rx="20" fill="url(#g)"/>
  <circle cx="200" cy="115" r="68" fill="{fg}" opacity="0.14"/>
  <circle cx="200" cy="115" r="46" fill="{fg}" opacity="0.9"/>
  <path d="M180 115 L195 130 L225 98" fill="none" stroke="#FFFFFF" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"/>
  <text x="200" y="218" text-anchor="middle" font-family="Segoe UI, Arial, sans-serif" font-size="22" font-weight="700" fill="#1A202C">{title}</text>
  <text x="200" y="246" text-anchor="middle" font-family="Segoe UI, Arial, sans-serif" font-size="14" font-weight="600" fill="{fg}">{subtitle}</text>
</svg>"""
        with open(os.path.join(img_dir, filename), "w", encoding="utf-8") as f:
            f.write(svg)


def seed_database(db: DatabaseManager, static_img_dir: str | None = None) -> None:
    """Populate database with clean realistic demo data if empty."""
    if static_img_dir is None:
        static_img_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "static", "img", "products")
    _generate_product_svgs(static_img_dir)

    with db.transaction() as conn:
        existing = conn.execute("SELECT COUNT(*) FROM users").fetchone()[0]
        if existing > 0:
            return

        pwd_hash = hash_password("Password123!")

        # 1. Users (Customer, 2 Vendors, DeliveryAgent, Administrator)
        users_data = [
            ("Sara Ahmed", "customer@freshcart.eg", "+201001112233", pwd_hash, "Customer", "en", "Active", 1),
            ("Nile Organic Market", "vendor@freshcart.eg", "+201002223344", pwd_hash, "Vendor", "en", "Active", 1),
            ("Cairo Artisan Bakery", "bakery@freshcart.eg", "+201003334455", pwd_hash, "Vendor", "en", "Active", 1),
            ("Karim Hassan", "driver@freshcart.eg", "+201004445566", pwd_hash, "DeliveryAgent", "en", "Active", 1),
            ("Amira Mansour", "admin@freshcart.eg", "+201005556677", pwd_hash, "Administrator", "en", "Active", 1),
            ("Omar Youssef", "omar@freshcart.eg", "+201006667788", pwd_hash, "Customer", "ar", "Active", 1),
        ]
        conn.executemany(
            """
            INSERT INTO users (full_name, email, phone, password_hash, role, preferred_language, status, is_verified)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            users_data,
        )

        # Lookup user IDs
        uid = {r["email"]: r["user_id"] for r in conn.execute("SELECT user_id, email FROM users").fetchall()}

        # Role specialization rows
        conn.execute("INSERT INTO customers (customer_id) VALUES (?)", (uid["customer@freshcart.eg"],))
        conn.execute("INSERT INTO customers (customer_id) VALUES (?)", (uid["omar@freshcart.eg"],))

        conn.execute(
            """
            INSERT INTO vendors (vendor_id, store_name, store_description, business_license_no, rating, is_active)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (uid["vendor@freshcart.eg"], "Nile Organic Market", "Farm-fresh organic produce, dairy, and pantry staples across Cairo.", "REG-EG-88241", 4.85, 1),
        )
        conn.execute(
            """
            INSERT INTO vendors (vendor_id, store_name, store_description, business_license_no, rating, is_active)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (uid["bakery@freshcart.eg"], "Cairo Artisan Bakery", "Daily stone-baked sourdough, pastries, and specialty coffee.", "REG-EG-91032", 4.92, 1),
        )

        conn.execute(
            """
            INSERT INTO delivery_agents (agent_id, vehicle_type, license_plate, current_latitude, current_longitude, is_available, active_deliveries_count)
            VALUES (?, 'Motorcycle', 'CA-4821-EG', 30.044420, 31.235712, 1, 1)
            """,
            (uid["driver@freshcart.eg"],),
        )

        # Shopping carts for customers
        conn.execute("INSERT INTO shopping_carts (user_id) VALUES (?)", (uid["customer@freshcart.eg"],))
        conn.execute("INSERT INTO shopping_carts (user_id) VALUES (?)", (uid["omar@freshcart.eg"],))

        # Addresses
        conn.execute(
            """
            INSERT INTO addresses (user_id, label, street, building_no, floor_no, apartment_no, city, state, postal_code, latitude, longitude, is_default)
            VALUES (?, 'Home', '14 El-Tahrir Street, Dokki', '14', '4', '12', 'Giza', 'Greater Cairo', '12311', 30.038500, 31.211900, 1)
            """,
            (uid["customer@freshcart.eg"],),
        )
        conn.execute(
            """
            INSERT INTO addresses (user_id, label, street, building_no, floor_no, apartment_no, city, state, postal_code, latitude, longitude, is_default)
            VALUES (?, 'Work', 'Smart Village B24, Cairo-Alex Desert Rd', 'B24', '2', '205', '6th of October', 'Giza', '12577', 30.071100, 31.019500, 0)
            """,
            (uid["customer@freshcart.eg"],),
        )
        conn.execute(
            """
            INSERT INTO addresses (user_id, label, street, building_no, floor_no, apartment_no, city, state, postal_code, latitude, longitude, is_default)
            VALUES (?, 'Home', '22 Abbas El-Akkad St, Nasr City', '22', '6', '18', 'Cairo', 'Cairo', '11765', 30.056100, 31.330100, 1)
            """,
            (uid["omar@freshcart.eg"],),
        )

        # 2. Categories (EN & AR)
        categories = [
            ("Fruits & Vegetables", "فواكه وخضروات", "/static/img/products/tomatoes.svg", 1),
            ("Dairy & Eggs", "منتجات الألبان والبيض", "/static/img/products/milk.svg", 2),
            ("Bakery", "مخبوزات", "/static/img/products/sourdough.svg", 3),
            ("Beverages", "مشروبات", "/static/img/products/orange_juice.svg", 4),
            ("Meat & Poultry", "لحوم ودواجن", "/static/img/products/chicken.svg", 5),
            ("Pantry & Groceries", "سلع تموينية وبقالة", "/static/img/products/olive_oil.svg", 6),
        ]
        conn.executemany(
            "INSERT INTO categories (name_en, name_ar, icon_url, display_order, is_active) VALUES (?, ?, ?, ?, 1)",
            categories,
        )
        cat = {r["name_en"]: r["category_id"] for r in conn.execute("SELECT category_id, name_en FROM categories").fetchall()}

        # 3. Products (14 items with nutrition, allergens, expiry, low-stock & out-of-stock examples)
        v1 = uid["vendor@freshcart.eg"]
        v2 = uid["bakery@freshcart.eg"]
        today = date.today()
        d7 = (today + timedelta(days=7)).isoformat()
        d14 = (today + timedelta(days=14)).isoformat()
        d180 = (today + timedelta(days=180)).isoformat()

        products: List[Tuple] = [
            (v1, cat["Fruits & Vegetables"], "Organic Vine Tomatoes (1kg)", "طماطم عضوية طازجة (١ كجم)",
             "Sun-ripened organic vine tomatoes handpicked from Nile Delta farms.", "طماطم عضوية ناضجة تحت الشمس من مزارع الدلتا.",
             "NileHarvest", 42.00, 35.00, 48, 5, 0, "100% Organic Vine Tomatoes", "18 kcal, 3.9g Carbs, 14mg Vitamin C per 100g", "None", d7, "/static/img/products/tomatoes.svg", 4.80, 12),
            (v1, cat["Fruits & Vegetables"], "Hass Avocados (Pack of 3)", "أفوكادو هاس (٣ حبات)",
             "Creamy ready-to-eat Hass avocados packed with healthy fats.", "أفوكادو هاس كريمي غني بالدهون الصحية.",
             "GreenValley", 115.00, None, 22, 5, 0, "Fresh Hass Avocados", "160 kcal, 15g Healthy Fat, 7g Fiber per 100g", "None", d7, "/static/img/products/avocado.svg", 4.70, 8),
            (v1, cat["Dairy & Eggs"], "Fresh Farm Whole Milk (1L)", "حليب مزارع طازج كامل الدسم (١ لتر)",
             "Pasteurized pure cow milk with zero preservatives.", "حليب بقري طبيعي مبستر بدون مواد حافظة.",
             "Labanita", 48.00, 44.00, 35, 6, 0, "100% Pure Cow Milk (3.5% Fat)", "62 kcal, 3.2g Protein, 120mg Calcium per 100ml", "Contains: Dairy (Lactose)", d7, "/static/img/products/milk.svg", 4.90, 19),
            (v1, cat["Dairy & Eggs"], "Free-Range Brown Eggs (12 Pack)", "بيض بلدي حر (١٢ بيضة)",
             "Farm-fresh free-range eggs rich in omega-3.", "بيض طازج غني بالأوميجا ٣.",
             "NileHarvest", 85.00, None, 3, 5, 0, "100% Fresh Grade-A Chicken Eggs", "143 kcal, 13g Protein per 100g", "Contains: Eggs", d14, "/static/img/products/eggs.svg", 4.85, 14),
            (v1, cat["Dairy & Eggs"], "Traditional White Feta Cheese (500g)", "جبنة فيتا بيضاء تقليدية (٥٠٠ جم)",
             "Brined artisanal white feta made from natural milk.", "جبنة فيتا تقليدية مصنوعة من الحليب الطبيعي.",
             "DinaFarms", 98.00, 89.00, 18, 5, 0, "Pasteurized Milk, Sea Salt, Microbial Rennet", "264 kcal, 14g Protein, 21g Fat per 100g", "Contains: Dairy", d14, "/static/img/products/feta.svg", 4.65, 9),
            (v2, cat["Bakery"], "Artisan Country Sourdough Loaf", "خبز الساوردو الريفي الطازج",
             "Slow-fermented 24-hour sourdough baked crisp every morning.", "خبز ساوردو مخمر ٢٤ ساعة مخبوز طازجاً كل صباح.",
             "CairoBake", 75.00, None, 15, 4, 0, "Unbleached Wheat Flour, Water, Sea Salt, Wild Sourdough Starter", "245 kcal, 8.5g Protein, 49g Carbs per 100g", "Contains: Gluten (Wheat)", d7, "/static/img/products/sourdough.svg", 4.95, 21),
            (v2, cat["Bakery"], "French Butter Croissants (4 Pack)", "كرواسون بالزبدة الفرنسية (٤ قطع)",
             "Flaky golden croissants laminated with Normandy butter.", "كرواسون مقرمش ومورق بالزبدة الطبيعية.",
             "CairoBake", 110.00, 95.00, 0, 5, 1, "Wheat Flour, Cultured Butter, Milk, Yeast, Sugar, Eggs", "406 kcal, 8g Protein, 21g Fat per 100g", "Contains: Wheat, Dairy, Eggs", d7, "/static/img/products/croissant.svg", 4.88, 17),
            (v1, cat["Beverages"], "Cold-Pressed Valencia Orange Juice (1L)", "عصير برتقال فالنسيا معصور على البارد (١ لتر)",
             "No added sugar, 100% fresh Egyptian Valencia oranges.", "عصير برتقال طبيعي ١٠٠٪ بدون سكر مضاف.",
             "CitrusCo", 68.00, None, 28, 5, 0, "100% Fresh Valencia Orange Juice", "45 kcal, 10g Carbs, 50mg Vitamin C per 100ml", "None", d7, "/static/img/products/orange_juice.svg", 4.75, 11),
            (v2, cat["Beverages"], "Specialty Arabica Roast Coffee (250g)", "قهوة أرابيكا محمصة مختصة (٢٥٠ جم)",
             "Medium-dark roasted single-origin Arabica beans with cocoa notes.", "حبوب أرابيكا محمصة بإيحاءات الكاكاو.",
             "CairoRoast", 210.00, 185.00, 20, 5, 0, "100% Single-Origin Arabica Coffee Beans", "2 kcal per 100ml brewed", "None", d180, "/static/img/products/arabica_coffee.svg", 4.92, 16),
            (v1, cat["Meat & Poultry"], "Antibiotic-Free Chicken Breast (500g)", "صدور دجاج خالية من المضادات (٥٠٠ جم)",
             "Fresh chilled skinless boneless chicken breast fillets.", "صدور دجاج طازجة مبردة خالية من العظم والجلد.",
             "PureFarms", 145.00, None, 19, 5, 0, "100% Fresh Halal Chicken Breast", "165 kcal, 31g Protein, 3.6g Fat per 100g", "None", d7, "/static/img/products/chicken.svg", 4.78, 10),
            (v1, cat["Meat & Poultry"], "Grass-Fed Lean Beef Mince (500g)", "لحم بقري مفروم قليل الدسم (٥٠٠ جم)",
             "Freshly minced 90% lean grass-fed Egyptian beef.", "لحم بقري بلدي مفروم طازج ٩٠٪ خالي من الدهون.",
             "PureFarms", 230.00, 215.00, 14, 4, 0, "100% Fresh Halal Grass-Fed Beef", "176 kcal, 20g Protein, 10g Fat per 100g", "None", d7, "/static/img/products/beef.svg", 4.82, 7),
            (v1, cat["Pantry & Groceries"], "Sinai Extra Virgin Olive Oil (500ml)", "زيت زيتون بكر ممتاز من سيناء (٥٠٠ مل)",
             "First cold-pressed organic olive oil from North Sinai.", "زيت زيتون عضوي معصور على البارد من شمال سيناء.",
             "SinaiGold", 260.00, 235.00, 25, 5, 0, "100% Organic Extra Virgin Olive Oil", "884 kcal, 100g Monounsaturated & Healthy Fats per 100ml", "None", d180, "/static/img/products/olive_oil.svg", 4.94, 24),
            (v1, cat["Pantry & Groceries"], "Mountain Sidr Raw Honey (400g)", "عسل سدر جبلي خام (٤٠٠ جم)",
             "Unfiltered raw blossom honey rich in natural antioxidants.", "عسل سدر طبيعي خام غير مفلتر.",
             "NileBee", 290.00, None, 12, 3, 0, "100% Pure Raw Sidr Honey", "304 kcal, 82g Natural Sugars per 100g", "Not suitable for infants under 1 year", d180, "/static/img/products/honey.svg", 4.96, 15),
            (v2, cat["Pantry & Groceries"], "Artisan Bronze-Die Fusilli Pasta (500g)", "مكرونة فوسيلي إيطالية فاخرة (٥٠٠ جم)",
             "Slow-dried durum wheat semolina pasta.", "مكرونة سميد القمح القاسي مجففة ببطء.",
             "CasaPasta", 55.00, 49.00, 40, 8, 0, "100% Durum Wheat Semolina, Water", "355 kcal, 12g Protein, 72g Carbs per 100g", "Contains: Gluten (Wheat)", d180, "/static/img/products/pasta.svg", 4.72, 6),
        ]
        conn.executemany(
            """
            INSERT INTO products (
                vendor_id, category_id, name_en, name_ar, description_en, description_ar,
                brand, price, discount_price, stock_quantity, low_stock_threshold, is_out_of_stock,
                ingredients, nutrition_info, allergen_info, expiry_date, primary_image_url, avg_rating, total_reviews
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            products,
        )

        # Sync product_images rows for every product
        for row in conn.execute("SELECT product_id, primary_image_url FROM products").fetchall():
            conn.execute(
                "INSERT INTO product_images (product_id, image_url, display_order) VALUES (?, ?, 1)",
                (row["product_id"], row["primary_image_url"]),
            )

        # 4. Delivery Time Slots (Today and Tomorrow)
        d0 = today.isoformat()
        d1 = (today + timedelta(days=1)).isoformat()
        slots = [
            (d0, "12:00", "14:00", 25, 3, 1),
            (d0, "15:00", "17:00", 25, 5, 1),
            (d0, "18:00", "20:00", 25, 2, 1),
            (d1, "10:00", "12:00", 25, 0, 1),
            (d1, "14:00", "16:00", 25, 0, 1),
        ]
        conn.executemany(
            "INSERT INTO delivery_time_slots (slot_date, start_time, end_time, max_orders, current_orders, is_active) VALUES (?, ?, ?, ?, ?, ?)",
            slots,
        )

        # 5. Promotions
        admin_id = uid["admin@freshcart.eg"]
        start_d = (today - timedelta(days=10)).isoformat()
        end_d = (today + timedelta(days=60)).isoformat()
        expired_d = (today - timedelta(days=1)).isoformat()
        promos = [
            ("WELCOME10", "PERCENTAGE", 10.00, 100.00, 50.00, start_d, end_d, 500, 12, 1, admin_id),
            ("FRESH20", "PERCENTAGE", 20.00, 150.00, 80.00, start_d, end_d, 200, 5, 1, admin_id),
            ("SAVE50", "FIXED", 50.00, 250.00, None, start_d, end_d, 100, 3, 1, admin_id),
            ("EXPIRED5", "PERCENTAGE", 5.00, 50.00, 25.00, start_d, expired_d, 100, 1, 1, admin_id),
        ]
        conn.executemany(
            """
            INSERT INTO promotions (code, discount_type, discount_value, min_order_amount, max_discount_amount, start_date, end_date, usage_limit, times_used, is_active, created_by)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            promos,
        )

        # 6. Sample Orders across lifecycle (Delivered, OutForDelivery, ReadyForPickup, Confirmed)
        cust_id = uid["customer@freshcart.eg"]
        omar_id = uid["omar@freshcart.eg"]
        drv_id = uid["driver@freshcart.eg"]
        addr1 = conn.execute("SELECT address_id FROM addresses WHERE user_id = ? AND is_default = 1", (cust_id,)).fetchone()["address_id"]
        addr_omar = conn.execute("SELECT address_id FROM addresses WHERE user_id = ?", (omar_id,)).fetchone()["address_id"]
        slot1 = conn.execute("SELECT slot_id FROM delivery_time_slots LIMIT 1").fetchone()["slot_id"]
        prod_rows = conn.execute("SELECT product_id, name_en, price, discount_price FROM products ORDER BY product_id").fetchall()
        p_tom, p_milk, p_oil, p_bread = prod_rows[0], prod_rows[2], prod_rows[11], prod_rows[5]

        # Delivered historical order for Sara (enables review & reorder right away!)
        conn.execute(
            """
            INSERT INTO orders (order_number, customer_id, vendor_id, address_id, slot_id, status, subtotal, tax_amount, delivery_fee, discount_amount, total_amount, payment_method, payment_status, delivered_at)
            VALUES ('ORD-20261210-1001', ?, ?, ?, ?, 'Delivered', 279.00, 39.06, 25.00, 0.00, 343.06, 'CreditCard', 'Paid', ?)
            """,
            (cust_id, v1, addr1, slot1, (datetime.now() - timedelta(days=2)).isoformat()),
        )
        o1_id = conn.execute("SELECT last_insert_rowid()").fetchone()[0]
        conn.execute(
            "INSERT INTO order_items (order_id, product_id, product_name_snapshot, unit_price, quantity, line_total) VALUES (?, ?, ?, ?, ?, ?)",
            (o1_id, p_milk["product_id"], p_milk["name_en"], 44.00, 1, 44.00),
        )
        conn.execute(
            "INSERT INTO order_items (order_id, product_id, product_name_snapshot, unit_price, quantity, line_total) VALUES (?, ?, ?, ?, ?, ?)",
            (o1_id, p_oil["product_id"], p_oil["name_en"], 235.00, 1, 235.00),
        )
        conn.execute(
            """
            INSERT INTO payments (order_id, method, amount, status, gateway_name, gateway_transaction_id, gateway_response_code, paid_at)
            VALUES (?, 'CreditCard', 343.06, 'Success', 'PaymobSandbox-PCI', 'TX-CC-SEED1001', 'APPROVED_00', CURRENT_TIMESTAMP)
            """,
            (o1_id,),
        )
        conn.execute(
            """
            INSERT INTO invoices (order_id, invoice_number, subtotal, tax_amount, delivery_fee, total_amount)
            VALUES (?, 'INV-20261210-1001', 279.00, 39.06, 25.00, 343.06)
            """,
            (o1_id,),
        )
        conn.execute(
            """
            INSERT INTO deliveries (order_id, delivery_agent_id, assigned_by, status, picked_up_at, delivered_at, current_latitude, current_longitude, estimated_arrival_time)
            VALUES (?, ?, ?, 'Delivered', CURRENT_TIMESTAMP, CURRENT_TIMESTAMP, 30.038500, 31.211900, CURRENT_TIMESTAMP)
            """,
            (o1_id, drv_id, admin_id),
        )
        conn.execute(
            "INSERT INTO product_reviews (product_id, user_id, order_id, rating, comment) VALUES (?, ?, ?, 5, 'Super fresh milk and fast chilled delivery!')",
            (p_milk["product_id"], cust_id, o1_id),
        )

        # Active OutForDelivery order for Sara (live tracking demo)
        conn.execute(
            """
            INSERT INTO orders (order_number, customer_id, vendor_id, address_id, slot_id, status, subtotal, tax_amount, delivery_fee, discount_amount, total_amount, payment_method, payment_status)
            VALUES ('ORD-20261216-1002', ?, ?, ?, ?, 'OutForDelivery', 105.00, 14.70, 25.00, 0.00, 144.70, 'CashOnDelivery', 'Pending')
            """,
            (cust_id, v1, addr1, slot1),
        )
        o2_id = conn.execute("SELECT last_insert_rowid()").fetchone()[0]
        conn.execute(
            "INSERT INTO order_items (order_id, product_id, product_name_snapshot, unit_price, quantity, line_total) VALUES (?, ?, ?, ?, ?, ?)",
            (o2_id, p_tom["product_id"], p_tom["name_en"], 35.00, 3, 105.00),
        )
        conn.execute(
            """
            INSERT INTO payments (order_id, method, amount, status, gateway_name, gateway_transaction_id, gateway_response_code)
            VALUES (?, 'CashOnDelivery', 144.70, 'Pending', 'CashOnDelivery', 'COD-SEED1002', 'COD_SCHEDULED')
            """,
            (o2_id,),
        )
        conn.execute(
            """
            INSERT INTO invoices (order_id, invoice_number, subtotal, tax_amount, delivery_fee, total_amount)
            VALUES (?, 'INV-20261216-1002', 105.00, 14.70, 25.00, 144.70)
            """,
            (o2_id,),
        )
        conn.execute(
            """
            INSERT INTO deliveries (order_id, delivery_agent_id, assigned_by, status, picked_up_at, current_latitude, current_longitude, estimated_arrival_time, delivery_notes)
            VALUES (?, ?, ?, 'OutForDelivery', CURRENT_TIMESTAMP, 30.041200, 31.224800, ?, 'Courier is 12 mins away near Dokki Square.')
            """,
            (o2_id, drv_id, admin_id, (datetime.now() + timedelta(minutes=12)).strftime("%Y-%m-%d %H:%M")),
        )

        # ReadyForPickup order for Omar (so Admin can test assigning a Delivery Agent immediately)
        conn.execute(
            """
            INSERT INTO orders (order_number, customer_id, vendor_id, address_id, slot_id, status, subtotal, tax_amount, delivery_fee, discount_amount, total_amount, payment_method, payment_status)
            VALUES ('ORD-20261216-1003', ?, ?, ?, ?, 'ReadyForPickup', 150.00, 21.00, 25.00, 0.00, 196.00, 'DigitalWallet', 'Paid')
            """,
            (omar_id, v2, addr_omar, slot1),
        )
        o3_id = conn.execute("SELECT last_insert_rowid()").fetchone()[0]
        conn.execute(
            "INSERT INTO order_items (order_id, product_id, product_name_snapshot, unit_price, quantity, line_total) VALUES (?, ?, ?, ?, ?, ?)",
            (o3_id, p_bread["product_id"], p_bread["name_en"], 75.00, 2, 150.00),
        )
        conn.execute(
            """
            INSERT INTO payments (order_id, method, amount, status, gateway_name, gateway_transaction_id, gateway_response_code, paid_at)
            VALUES (?, 'DigitalWallet', 196.00, 'Success', 'InstaPayWalletGW', 'TX-DW-SEED1003', 'WALLET_OK', CURRENT_TIMESTAMP)
            """,
            (o3_id,),
        )
        conn.execute(
            "INSERT INTO invoices (order_id, invoice_number, subtotal, tax_amount, delivery_fee, total_amount) VALUES (?, 'INV-20261216-1003', 150.00, 21.00, 25.00, 196.00)",
            (o3_id,),
        )

        # Support ticket sample
        conn.execute(
            """
            INSERT INTO support_tickets (ticket_number, user_id, order_id, ticket_type, issue_category, subject, description, status, priority)
            VALUES ('TKT-2026-0001', ?, ?, 'OrderIssue', 'LateDelivery', 'Request insulated bag for dairy', 'Please make sure chilled items remain sealed during transit.', 'InProgress', 'Medium')
            """,
            (cust_id, o1_id),
        )
        t_id = conn.execute("SELECT last_insert_rowid()").fetchone()[0]
        conn.execute(
            "INSERT INTO ticket_responses (ticket_id, responder_id, response_text) VALUES (?, ?, 'Noted! All Nile Organic Market dairy deliveries now travel in insulated cooler bags.')",
            (t_id, admin_id),
        )

        # Initial vendor low-stock & customer welcome notifications
        conn.execute(
            "INSERT INTO notifications (user_id, channel, notification_type, title, message) VALUES (?, 'Email', 'LOW_STOCK_ALERT', 'Low Stock Alert: Free-Range Brown Eggs (12 Pack)', 'Stock is currently 3 units (below threshold 5). Please restock soon.')",
            (v1,),
        )
        conn.execute(
            "INSERT INTO notifications (user_id, channel, notification_type, title, message) VALUES (?, 'Push', 'ORDER_STATUS_CHANGED', 'Order Out for Delivery', 'Your order ORD-20261216-1002 is out for delivery with Karim Hassan.')",
            (cust_id,),
        )
        conn.execute(
            "INSERT INTO audit_logs (user_id, action, entity_name, entity_id, details) VALUES (?, 'SYSTEM_SEED', 'Database', 1, 'Initialized FreshCart Phase 2 database with demo dataset.')",
            (admin_id,),
        )
