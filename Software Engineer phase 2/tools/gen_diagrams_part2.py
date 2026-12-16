"""Generate Architecture (ARCH1-3), MVC Implementation Class Diagrams (MVC_CD1-2, DP),
Bonus Object (OBJ1-2) & Communication (COMM1-3) Diagrams, and Jira Scrum Board visual."""

from __future__ import annotations

import os
import sys

sys.path.insert(0, os.path.dirname(__file__))

from diagram_engine import esc, render_svg_to_png, uml_class_box

BASE = r"c:\Users\PC\Desktop\ECU\Software Engineering_\Project\Software Engineer phase 2"


def arrow(pts, label="", dashed=False, marker_end="arrow-filled", marker_start="", color="#334155", lx_off=0, ly_off=-8):
    d = "M " + " L ".join(f"{p[0]} {p[1]}" for p in pts)
    dash = ' stroke-dasharray="6,4"' if dashed else ""
    ms = f' marker-start="url(#{marker_start})"' if marker_start else ""
    me = f' marker-end="url(#{marker_end})"' if marker_end else ""
    parts = [f'<path d="{d}" fill="none" stroke="{color}" stroke-width="1.6"{dash}{ms}{me}/>']
    if label:
        mid = len(pts) // 2
        p1, p2 = pts[max(0, mid - 1)], pts[min(len(pts) - 1, mid)]
        mx, my = (p1[0] + p2[0]) / 2 + lx_off, (p1[1] + p2[1]) / 2 + ly_off
        parts.append(f'<rect x="{mx - len(label)*3.1 - 4}" y="{my - 10}" width="{len(label)*6.2 + 8}" height="14" fill="#ffffff" fill-opacity="0.92"/>')
        parts.append(f'<text x="{mx}" y="{my}" text-anchor="middle" font-family="Segoe UI, Arial" font-size="10" font-weight="600" fill="{color}">{esc(label)}</text>')
    return "\n".join(parts)


def obj_box(x, y, w, title_underlined, slots, fill="#e0f2fe", border="#1e293b"):
    """Render an Object Diagram / Communication Diagram object instance box (underlined title)."""
    lh = 16
    hdr_h = 28
    body_h = max(20, len(slots) * lh + 10) if slots else 8
    th = hdr_h + (body_h if slots else 0)
    parts = [
        '<g filter="url(#shadow)">',
        f'<rect x="{x}" y="{y}" width="{w}" height="{th}" rx="4" fill="#ffffff" stroke="{border}" stroke-width="1.6"/>',
        f'<rect x="{x}" y="{y}" width="{w}" height="{hdr_h}" rx="4" fill="{fill}" stroke="{border}" stroke-width="1.6"/>',
        f'<text x="{x + w/2}" y="{y + 18}" text-anchor="middle" font-family="Segoe UI, Arial" font-size="12" font-weight="700" text-decoration="underline" fill="#0f172a">{esc(title_underlined)}</text>',
    ]
    if slots:
        parts.append(f'<line x1="{x}" y1="{y + hdr_h}" x2="{x + w}" y2="{y + hdr_h}" stroke="{border}" stroke-width="1.2"/>')
        for i, s in enumerate(slots):
            parts.append(f'<text x="{x + 8}" y="{y + hdr_h + 15 + i*lh}" font-family="Consolas, monospace" font-size="10" fill="#1e293b">{esc(s)}</text>')
    parts.append("</g>")
    return "\n".join(parts), {
        "top": (x + w / 2, y),
        "bottom": (x + w / 2, y + th),
        "left": (x, y + th / 2),
        "right": (x + w, y + th / 2),
        "h": th,
    }


# ------------------------------------------------------------------
# 1. SYSTEM ARCHITECTURE DIAGRAMS (ARCH1, ARCH2, ARCH3)
# ------------------------------------------------------------------
def gen_architecture():
    arch_dir = os.path.join(BASE, "04_System_Architecture")

    # ARCH1: Layered + Client-Server + Event-Driven Architecture
    w, h = 1360, 820
    svg = []

    def layer(x, y, lw, lh, title, sub, fill, stroke):
        return (
            f'<rect x="{x}" y="{y}" width="{lw}" height="{lh}" rx="10" fill="{fill}" stroke="{stroke}" stroke-width="1.8" filter="url(#shadow)"/>'
            f'<text x="{x + 18}" y="{y + 24}" font-family="Segoe UI" font-size="14" font-weight="700" fill="{stroke}">{esc(title)}</text>'
            f'<text x="{x + lw - 18}" y="{y + 24}" text-anchor="end" font-family="Segoe UI" font-size="11" font-weight="600" fill="#475569">{esc(sub)}</text>'
        )

    def box(x, y, bw, bh, title, desc, fill="#ffffff", stroke="#334155"):
        return (
            f'<rect x="{x}" y="{y}" width="{bw}" height="{bh}" rx="6" fill="{fill}" stroke="{stroke}" stroke-width="1.4"/>'
            f'<text x="{x + bw/2}" y="{y + 22}" text-anchor="middle" font-family="Segoe UI" font-size="12" font-weight="700" fill="#0f172a">{esc(title)}</text>'
            f'<text x="{x + bw/2}" y="{y + 40}" text-anchor="middle" font-family="Segoe UI" font-size="10" fill="#475569">{esc(desc)}</text>'
        )

    # Layer 1: Client / Presentation
    svg.append(layer(30, 20, 1020, 125, "1. Client & Presentation Tier (Client-Server + MVC View Layer)", "NFR-1, NFR-16, NFR-17, NFR-21", "#f0fdfa", "#0f766e"))
    for i, (t, d) in enumerate([
        ("Customer Web & Mobile", "Responsive Bootstrap 5.3 EN/AR (RTL)"),
        ("Vendor Hub Portal", "Inventory, Low-Stock Alerts & Orders"),
        ("Delivery Agent Portal", "Assigned Queues & GPS/ETA Telemetry"),
        ("Admin Console", "Users, Dispatch, Promos, Reports & Support"),
    ]):
        svg.append(box(50 + i * 245, 58, 228, 70, t, d, "#ffffff", "#0f766e"))

    # Layer 2: Web / MVC Controller Tier
    svg.append(layer(30, 175, 1020, 130, "2. Web & Security Controller Tier (Flask MVC Blueprints + Guards)", "NFR-5, NFR-8, NFR-10, NFR-11", "#eff6ff", "#1d4ed8"))
    for i, (t, d) in enumerate([
        ("CSRF & Session Middleware", "30-min timeout, CSRF tokens, TLS"),
        ("RBAC Authorization Guard", "@role_required(Customer|Vendor|Agent|Admin)"),
        ("8 MVC Blueprints", "Auth, Catalogue, Cart, Checkout, Orders, Ops"),
        ("Jinja2 SSR + JSON API", "XSS auto-escape & Promo AJAX endpoint"),
    ]):
        svg.append(box(50 + i * 245, 215, 228, 72, t, d, "#ffffff", "#1d4ed8"))

    # Layer 3: Business Logic & Patterns Tier
    svg.append(layer(30, 335, 1020, 165, "3. Business Logic, Domain Services & GoF Design Patterns Tier", "NFR-3, NFR-25 (Modular Cohesion)", "#fffbeb", "#b45309"))
    for i, (t, d) in enumerate([
        ("8 Domain Services", "Auth, Catalogue, Cart, Checkout, Order, Vendor..."),
        ("Strategy & Factory Method", "PaymentStrategy, DiscountStrategy, ReportFactory"),
        ("Observer Event Bus", "EventManager -> Notif, AuditLog, InventoryAlert"),
        ("OOP Domain Models", "User hierarchy, Product, Order, Delivery, Ticket"),
    ]):
        svg.append(box(50 + i * 245, 378, 228, 102, t, d, "#ffffff", "#b45309"))

    # Layer 4: Data Persistence Tier
    svg.append(layer(30, 530, 1020, 130, "4. Data Access & Relational Persistence Tier (Repository / Singleton Pattern)", "NFR-6, NFR-7, NFR-13, NFR-15", "#faf5ff", "#7e22ce"))
    svg.append(box(50, 570, 300, 72, "DatabaseManager (Singleton)", "Thread-safe connection pool & ACID transactions", "#ffffff", "#7e22ce"))
    svg.append(box(380, 570, 315, 72, "SQLite 3 / PostgreSQL 14+ (24 Tables)", "3NF Schema, FK Constraints, B-Tree Indexes", "#ffffff", "#7e22ce"))
    svg.append(box(725, 570, 305, 72, "Security & Compliance Store", "bcrypt Hashes, Tokenized TX IDs, Audit Logs", "#ffffff", "#7e22ce"))

    # External Integration Column (Client-Server / Service Adapters)
    svg.append(layer(1080, 175, 250, 485, "External Gateways", "Service Adapters", "#fff1f2", "#be123c"))
    svg.append(box(1100, 235, 210, 88, "Payment Gateway API", "PCI-DSS Tokenized Charge & Refund", "#ffffff", "#be123c"))
    svg.append(box(1100, 355, 210, 88, "SMS / Email / Push API", "OTP Codes & Order/Stock Alerts", "#ffffff", "#be123c"))
    svg.append(box(1100, 475, 210, 88, "Map & Geolocation API", "Address Geocoding & Live ETA", "#ffffff", "#be123c"))

    # Arrows between layers
    svg.append(arrow([(540, 145), (540, 175)], "HTTPS / Form & JSON"))
    svg.append(arrow([(540, 305), (540, 335)], "Service Method Calls"))
    svg.append(arrow([(540, 500), (540, 530)], "Parameterized SQL Queries"))
    svg.append(arrow([(1050, 405), (1100, 279)], "Strategy", dashed=True))
    svg.append(arrow([(1050, 425), (1100, 399)], "Observer", dashed=True))
    svg.append(arrow([(1050, 445), (1100, 519)], "GPS / Map", dashed=True))

    # Architectural summary strip
    svg.append('<rect x="30" y="685" width="1300" height="105" rx="8" fill="#f8fafc" stroke="#cbd5e1" stroke-width="1.4"/>')
    svg.append('<text x="50" y="712" font-family="Segoe UI" font-size="13" font-weight="700" fill="#0f172a">Applied Architectural Patterns Summary (Lecture 8):</text>')
    svg.append('<text x="50" y="735" font-family="Segoe UI" font-size="11.5" fill="#334155">1. Layered (4-Tier) Architecture: Separates Presentation, Controllers, Business Services, and Relational Persistence for modularity &amp; maintainability (NFR-25).</text>')
    svg.append('<text x="50" y="756" font-family="Segoe UI" font-size="11.5" fill="#334155">2. Model-View-Controller (MVC): Flask Blueprints route requests cleanly between Service/Model state and Bootstrap 5.3 RTL/LTR HTML5 Views.</text>')
    svg.append('<text x="50" y="777" font-family="Segoe UI" font-size="11.5" fill="#334155">3. Client-Server &amp; Publish-Subscribe (Event-Driven): Decouples checkout/stock mutations from notifications, low-stock alerts, and audit logging.</text>')

    render_svg_to_png("\n".join(svg), w, h, os.path.join(arch_dir, "ARCH1_System_Layered_Architecture.png"), title="System Architecture 1: 4-Tier Layered, MVC & Event-Driven Architecture")

    # ARCH2: MVC Request-Response Lifecycle
    w2, h2 = 1220, 560
    s2 = []
    nodes = [
        (40, 120, 185, 110, "Browser / Mobile", "HTML5 + Bootstrap 5.3\nLTR & Arabic RTL", "#f0fdfa", "#0f766e"),
        (290, 120, 215, 110, "MVC Controller", "Flask Blueprint + CSRF\n+ RBAC (@role_required)", "#eff6ff", "#1d4ed8"),
        (575, 120, 225, 110, "Service & Patterns", "Business Logic + Strategy\n+ Factory Method", "#fffbeb", "#b45309"),
        (870, 120, 290, 110, "Model & Database", "DatabaseManager (Singleton)\nSQLite / PostgreSQL (24 Tables)", "#faf5ff", "#7e22ce"),
        (575, 320, 225, 95, "EventManager (Observer)", "NotificationObserver\nAuditLogObserver\nInventoryAlertObserver", "#fff1f2", "#be123c"),
        (290, 320, 215, 95, "MVC View (Jinja2)", "base.html + Module Templates\nAuto-Escaped XSS Safety", "#ecfdf5", "#047857"),
    ]
    for nx, ny, nw, nh, nt, nd, nf, ns in nodes:
        s2.append(f'<rect x="{nx}" y="{ny}" width="{nw}" height="{nh}" rx="10" fill="{nf}" stroke="{ns}" stroke-width="1.8" filter="url(#shadow)"/>')
        s2.append(f'<text x="{nx + nw/2}" y="{ny + 28}" text-anchor="middle" font-family="Segoe UI" font-size="13" font-weight="700" fill="{ns}">{esc(nt)}</text>')
        for li, line in enumerate(nd.splitlines()):
            s2.append(f'<text x="{nx + nw/2}" y="{ny + 52 + li*16}" text-anchor="middle" font-family="Segoe UI" font-size="10.5" fill="#1e293b">{esc(line)}</text>')

    s2.append(arrow([(225, 160), (290, 160)], "1. HTTP Request"))
    s2.append(arrow([(505, 160), (575, 160)], "2. Call Service"))
    s2.append(arrow([(800, 160), (870, 160)], "3. ACID SQL"))
    s2.append(arrow([(870, 195), (800, 195)], "4. Rows / Models", dashed=True))
    s2.append(arrow([(688, 230), (688, 320)], "5. notify(event)"))
    s2.append(arrow([(800, 368), (1015, 368), (1015, 230)], "6. Persist Alerts/Audit"))
    s2.append(arrow([(575, 195), (505, 195)], "7. ViewModel", dashed=True))
    s2.append(arrow([(398, 230), (398, 320)], "8. render_template()"))
    s2.append(arrow([(290, 368), (132, 368), (132, 230)], "9. HTML5 Response", dashed=True))

    render_svg_to_png("\n".join(s2), w2, h2, os.path.join(arch_dir, "ARCH2_MVC_Request_Lifecycle.png"), title="System Architecture 2: MVC Pattern Request-Response & Observer Lifecycle")

    # ARCH3: UML Package & Deployment Diagram (Lecture 7)
    w3, h3 = 1280, 620
    s3 = []

    def pkg(x, y, pw, ph, name, items, fill="#f8fafc", stroke="#334155"):
        tab_w = min(pw - 10, max(110, len(name) * 7.8 + 20))
        parts = [
            f'<rect x="{x}" y="{y}" width="{tab_w}" height="24" rx="3" fill="{fill}" stroke="{stroke}" stroke-width="1.5"/>',
            f'<text x="{x + 10}" y="{y + 16}" font-family="Segoe UI" font-size="11.5" font-weight="700" fill="{stroke}">{esc(name)}</text>',
            f'<rect x="{x}" y="{y + 24}" width="{pw}" height="{ph - 24}" rx="4" fill="{fill}" stroke="{stroke}" stroke-width="1.6" filter="url(#shadow)"/>',
        ]
        for idx, it in enumerate(items):
            parts.append(f'<text x="{x + 14}" y="{y + 48 + idx * 18}" font-family="Consolas, monospace" font-size="11" fill="#1e293b">- {esc(it)}</text>')
        return "\n".join(parts)

    s3.append(pkg(40, 30, 260, 195, "app.controllers", ["auth_controller.py", "catalogue_controller.py", "cart_checkout_controller.py", "orders_controller.py", "operations_controller.py", "helpers.py (RBAC/CSRF)"], "#eff6ff", "#1d4ed8"))
    s3.append(pkg(360, 30, 260, 195, "app.templates & static", ["base.html (Bootstrap 5.3 RTL/LTR)", "auth/, catalogue/, cart/", "checkout/, orders/, vendor/", "delivery/, admin/, support/", "vendor/ (Offline CSS/JS/Icons)"], "#ecfdf5", "#047857"))
    s3.append(pkg(680, 30, 270, 210, "app.services", ["auth_service.py", "catalogue_service.py", "cart_service.py", "checkout_service.py", "order_service.py", "vendor_service.py", "delivery_service.py", "admin_support_service.py"], "#fffbeb", "#b45309"))
    s3.append(pkg(1000, 30, 240, 195, "app.patterns", ["singleton.py (DB & Config)", "observer.py (EventBus)", "strategy.py (Pay & Promo)", "factory.py (Pay & Reports)"], "#fff1f2", "#be123c"))
    s3.append(pkg(220, 320, 330, 155, "app.models", ["user_models.py (User, Customer, Vendor, Agent)", "catalogue_models.py (Category, Product, Review)", "commerce_models.py (Cart, Order, Invoice, Ticket)"], "#f0fdfa", "#0f766e"))
    s3.append(pkg(680, 320, 360, 155, "app.database", ["schema_sqlite.sql (24 Tables, 3NF)", "schema_postgres.sql (Production DDL)", "seed.py (Bilingual Demo Dataset + SVGs)"], "#faf5ff", "#7e22ce"))

    s3.append(arrow([(300, 120), (360, 120)], "«renders»", dashed=True))
    s3.append(arrow([(300, 160), (680, 160)], "«invokes»", dashed=True))
    s3.append(arrow([(950, 130), (1000, 130)], "«uses»", dashed=True))
    s3.append(arrow([(760, 240), (420, 320)], "«maps»", dashed=True))
    s3.append(arrow([(840, 240), (840, 320)], "«queries»", dashed=True))
    s3.append(arrow([(1120, 225), (1000, 320)], "«manages»", dashed=True))
    render_svg_to_png("\n".join(s3), w3, h3, os.path.join(arch_dir, "ARCH3_Package_and_Deployment_Diagram.png"), title="System Architecture 3: UML Package Dependency & Modular Deployment Structure")


# ------------------------------------------------------------------
# 2. MVC IMPLEMENTATION CLASS DIAGRAMS & APPLIED DESIGN PATTERNS
# ------------------------------------------------------------------
def gen_mvc_and_patterns():
    mvc_dir = os.path.join(BASE, "05_MVC_Implementation_Class_Diagram_and_Patterns")

    # MVC_CD1: Auth, Catalogue, Cart
    w1, h1 = 1600, 920
    s1 = []
    # Views
    v1, av1 = uml_class_box(30, 20, 300, "AuthTemplates (HTML/Bootstrap)", ["templates/auth/login.html", "templates/auth/register.html", "templates/auth/verify.html", "templates/auth/profile.html"], ["+ renderRTLorLTR(): HTML"], stereotype="«View»", header_fill="#dcfce7")
    v2, av2 = uml_class_box(550, 20, 320, "CatalogueTemplates (HTML/Bootstrap)", ["templates/catalogue/home.html", "templates/catalogue/products.html", "templates/catalogue/detail.html"], ["+ displayNutritionAndAllergens(): HTML"], stereotype="«View»", header_fill="#dcfce7")
    v3, av3 = uml_class_box(1120, 20, 320, "CartTemplates (HTML/Bootstrap)", ["templates/cart/cart.html", "templates/base.html (Cart Badge)"], ["+ renderLineTotals(): HTML"], stereotype="«View»", header_fill="#dcfce7")

    # Controllers
    c1, ac1 = uml_class_box(30, 240, 320, "AuthController (auth_bp)", ["- blueprint: Blueprint"], ["+ register(): Response", "+ verify(): Response", "+ login(): Response", "+ logout(): Response", "+ forgot_password(): Response", "+ profile(): Response", "+ switch_language(lang): Response"], stereotype="«Controller»", header_fill="#dbeafe")
    c2, ac2 = uml_class_box(540, 240, 340, "CatalogueController (catalogue_bp)", ["- blueprint: Blueprint"], ["+ home(): Response", "+ products(): Response", "+ detail(product_id: int): Response"], stereotype="«Controller»", header_fill="#dbeafe")
    c3, ac3 = uml_class_box(1110, 240, 340, "CartController (cart_bp)", ["- blueprint: Blueprint"], ["+ view_cart(): Response", "+ add_to_cart(): Response", "+ update_item(item_id: int): Response", "+ remove_item(item_id: int): Response"], stereotype="«Controller»", header_fill="#dbeafe")

    # Services
    sv1, asv1 = uml_class_box(30, 505, 340, "AuthService", ["- db: DatabaseManager", "- events: EventManager", "- config: AppConfig"], ["+ register_user(...): Tuple", "+ verify_otp(email, otp): Tuple", "+ login(ident, pwd): Tuple", "+ reset_password(email, otp, pwd): Tuple", "+ list_addresses(uid): List"], stereotype="«Service»", header_fill="#fef3c7")
    sv2, asv2 = uml_class_box(540, 505, 350, "CatalogueService", ["- db: DatabaseManager"], ["+ list_categories(): List", "+ search_products(q, cat, brand...): List", "+ get_product_detail(pid): Dict", "+ submit_review(uid, pid, r, c): Tuple"], stereotype="«Service»", header_fill="#fef3c7")
    sv3, asv3 = uml_class_box(1110, 505, 340, "CartService", ["- db: DatabaseManager", "- config: AppConfig"], ["+ get_cart_summary(uid): Dict", "+ add_item(uid, pid, qty): Tuple", "+ update_quantity(uid, iid, qty): Tuple", "+ remove_item(uid, iid): Tuple"], stereotype="«Service»", header_fill="#fef3c7")

    # Models
    m1, am1 = uml_class_box(40, 745, 320, "User / Customer / Address", ["+ user_id: int, role: str", "+ email: str, password_hash: str"], ["+ is_locked(now_iso): bool"], stereotype="«Model»", header_fill="#f3e8ff")
    m2, am2 = uml_class_box(560, 745, 320, "Category / Product / ProductReview", ["+ product_id: int, price: float", "+ stock_quantity: int, allergen_info: str"], ["+ effective_price(): float", "+ is_in_stock(): bool"], stereotype="«Model»", header_fill="#f3e8ff")
    m3, am3 = uml_class_box(1120, 745, 320, "ShoppingCart / CartItem", ["+ cart_id: int, user_id: int", "+ quantity: int"], ["+ get_line_total(): float", "+ calculate_subtotal(): float"], stereotype="«Model»", header_fill="#f3e8ff")

    s1.extend([v1, v2, v3, c1, c2, c3, sv1, sv2, sv3, m1, m2, m3])
    for ac, av, asv, am in [(ac1, av1, asv1, am1), (ac2, av2, asv2, am2), (ac3, av3, asv3, am3)]:
        s1.append(arrow([ac["top"], av["bottom"]], "renders", dashed=True))
        s1.append(arrow([ac["bottom"], asv["top"]], "delegates"))
        s1.append(arrow([asv["bottom"], am["top"]], "persists / maps"))
    render_svg_to_png("\n".join(s1), w1, h1, os.path.join(mvc_dir, "MVC_CD1_Core_Auth_Catalogue_Cart.png"), title="MVC Implementation Class Diagram 1: Auth, Catalogue & Shopping Cart Modules")

    # MVC_CD2: Checkout, Orders, Vendor, Delivery, Admin & Support
    w2, h2 = 1720, 940
    s2 = []
    cols = [
        ("CheckoutTemplates", "CheckoutController\n(checkout_bp)", "CheckoutService", "Order / Payment / Invoice",
         ["+ checkout(): Response", "+ api_validate_promo(): JSON"],
         ["+ validate_promo_code(): Tuple", "+ place_order(...): Tuple"],
         ["+ order_number: str", "+ total_amount: float"]),
        ("OrderTemplates", "OrdersController\n(orders_bp)", "OrderService", "Order / Refund",
         ["+ list_orders(): Response", "+ detail(oid): Response", "+ invoice(oid): Response", "+ cancel(oid): Response", "+ reorder(oid): Response"],
         ["+ list_customer_orders(): List", "+ cancel_order(oid, uid): Tuple", "+ reorder(oid, uid): Tuple"],
         ["+ can_cancel(): bool", "+ gateway_refund_id: str"]),
        ("VendorTemplates", "VendorController\n(vendor_bp)", "VendorService", "Vendor / Product",
         ["+ dashboard(): Response", "+ add_product(): Response", "+ update_stock(pid): Response", "+ order_action(oid, act): Response"],
         ["+ create_product(): Tuple", "+ update_stock(vid, pid, q): Tuple", "+ update_order_status(): Tuple"],
         ["+ store_name: str", "+ is_low_stock(): bool"]),
        ("DeliveryTemplates", "DeliveryController\n(delivery_bp)", "DeliveryService", "Delivery / DeliveryAgent",
         ["+ dashboard(): Response", "+ toggle_availability(): Response", "+ update_status(did): Response"],
         ["+ get_agent_dashboard(): Dict", "+ update_delivery_status(): Tuple"],
         ["+ vehicle_type: str", "+ current_lat/lng: float"]),
        ("AdminSupportTemplates", "Admin & Support\nControllers", "AdminSupportService", "Promotion / Ticket / Report",
         ["+ dashboard(): Response", "+ assign_delivery(): Response", "+ export_report(type): CSV", "+ tickets(): Response"],
         ["+ assign_delivery(aid, oid): Tuple", "+ create_promotion(...): Tuple", "+ generate_report(type): Dict", "+ respond_to_ticket(): Tuple"],
         ["+ ticket_number: str", "+ to_csv(): String"]),
    ]
    for idx, (vn, cn, sn, mn, cm, sm, ma) in enumerate(cols):
        cx = 25 + idx * 338
        bv, av = uml_class_box(cx, 25, 310, vn, ["templates/*.html"], ["+ render(): HTML"], stereotype="«View»", header_fill="#dcfce7")
        bc, ac = uml_class_box(cx, 185, 310, cn, ["- blueprint: Blueprint"], cm, stereotype="«Controller»", header_fill="#dbeafe")
        bs, asv = uml_class_box(cx, 440, 310, sn, ["- db: DatabaseManager", "- events: EventManager"], sm, stereotype="«Service»", header_fill="#fef3c7")
        bm, am = uml_class_box(cx, 710, 310, mn, ma, ["+ validate(): bool"], stereotype="«Model»", header_fill="#f3e8ff")
        s2.extend([bv, bc, bs, bm])
        s2.append(arrow([ac["top"], av["bottom"]], "renders", dashed=True))
        s2.append(arrow([ac["bottom"], asv["top"]], "calls"))
        s2.append(arrow([asv["bottom"], am["top"]], "manages"))
    render_svg_to_png("\n".join(s2), w2, h2, os.path.join(mvc_dir, "MVC_CD2_Checkout_Orders_Delivery_Vendor_Admin.png"), title="MVC Implementation Class Diagram 2: Checkout, Orders, Vendor, Delivery & Admin Modules")

    # DP_Applied_Design_Patterns.png (4 Implemented Design Patterns)
    wp, hp = 1660, 960
    sp = []
    # Quadrant backgrounds
    quads = [
        (20, 20, 790, 445, "1. Singleton Pattern (Creational - Lecture 9) — app/patterns/singleton.py", "#f0fdfa", "#0f766e"),
        (840, 20, 800, 445, "2. Observer / Pub-Sub Pattern (Behavioral - Lecture 9) — app/patterns/observer.py", "#fff1f2", "#be123c"),
        (20, 490, 790, 450, "3. Strategy Pattern (Behavioral - GoF) — app/patterns/strategy.py", "#eff6ff", "#1d4ed8"),
        (840, 490, 800, 450, "4. Factory Method Pattern (Creational - GoF) — app/patterns/factory.py", "#fffbeb", "#b45309"),
    ]
    for qx, qy, qw, qh, qt, qf, qs in quads:
        sp.append(f'<rect x="{qx}" y="{qy}" width="{qw}" height="{qh}" rx="10" fill="{qf}" stroke="{qs}" stroke-width="1.6"/>')
        sp.append(f'<text x="{qx + 16}" y="{qy + 25}" font-family="Segoe UI" font-size="13" font-weight="700" fill="{qs}">{esc(qt)}</text>')

    # Q1: Singleton
    dbm, adbm = uml_class_box(50, 60, 340, "DatabaseManager", ["- _instance: DatabaseManager {static}", "- _lock: Lock {static}", "+ db_path: str"], ["+ get_instance(db_path): DatabaseManager", "+ get_connection(): Connection", "+ transaction(): Iterator[Connection]", "+ initialize_schema(): void"], stereotype="«Singleton»")
    cfg, acfg = uml_class_box(430, 60, 350, "AppConfig", ["- _instance: AppConfig {static}", "+ vat_rate: float = 0.14", "+ max_failed_login_attempts: int = 5", "+ session_timeout_minutes: int = 30"], ["+ get_instance(): AppConfig"], stereotype="«Singleton»")
    sp.extend([dbm, cfg])

    # Q2: Observer
    em, aem = uml_class_box(865, 65, 295, "EventManager", ["- _observers: Dict[str, List]"], ["+ subscribe(evt, obs): void", "+ unsubscribe(evt, obs): void", "+ notify(evt, payload): void"], stereotype="«Subject»")
    eo, aeo = uml_class_box(1265, 60, 330, "EventObserver", [], ["+ update(event_type, payload): void"], stereotype="«interface»", abstract=True, header_fill="#f3e8ff")
    o1, ao1 = uml_class_box(865, 275, 235, "NotificationObserver", [], ["+ update(evt, payload)"], header_fill="#ffffff")
    o2, ao2 = uml_class_box(1120, 275, 235, "AuditLogObserver", [], ["+ update(evt, payload)"], header_fill="#ffffff")
    o3, ao3 = uml_class_box(1375, 275, 240, "InventoryAlertObserver", [], ["+ update(evt, payload)"], header_fill="#ffffff")
    sp.extend([em, eo, o1, o2, o3])
    sp.append(arrow([aem["right"], aeo["left"]], "notifies *"))
    for ao in (ao1, ao2, ao3):
        sp.append(arrow([ao["top"], aeo["bottom"]], dashed=True, marker_end="arrow-inherit"))

    # Q3: Strategy
    ps, aps = uml_class_box(225, 530, 360, "PaymentStrategy", [], ["+ pay(amount, metadata): PaymentResult", "+ refund(tx_id, amount): RefundResult"], stereotype="«interface»", abstract=True, header_fill="#f3e8ff")
    ps1, aps1 = uml_class_box(40, 745, 175, "CreditCardStrategy", [], ["+ pay()", "+ refund()"])
    ps2, aps2 = uml_class_box(230, 745, 175, "DebitCardStrategy", [], ["+ pay()", "+ refund()"])
    ps3, aps3 = uml_class_box(420, 745, 180, "DigitalWalletStrategy", [], ["+ pay()", "+ refund()"])
    ps4, aps4 = uml_class_box(615, 745, 175, "CashOnDeliveryStrategy", [], ["+ pay()", "+ refund()"])
    sp.extend([ps, ps1, ps2, ps3, ps4])
    for aps_i in (aps1, aps2, aps3, aps4):
        sp.append(arrow([aps_i["top"], aps["bottom"]], dashed=True, marker_end="arrow-inherit"))

    # Q4: Factory Method
    pf, apf = uml_class_box(865, 535, 330, "PaymentProcessorFactory", ["- _REGISTRY: Dict"], ["+ create(method: str): PaymentStrategy"], stereotype="«Factory»")
    rf, arf = uml_class_box(1235, 535, 370, "ReportGeneratorFactory", ["- _GENERATORS: Dict"], ["+ create(type: str): ReportGenerator", "+ available_types(): List[str]"], stereotype="«Factory»")
    rg, arg = uml_class_box(1020, 720, 560, "ReportGenerator -> Sales | Order | Revenue | UserActivity", ["+ report_type: str, title: str"], ["+ generate(conn): Dict", "+ to_csv(data): str"], stereotype="«Product Hierarchy»", header_fill="#ffffff")
    sp.extend([pf, rf, rg])
    sp.append(arrow([arf["bottom"], arg["top"]], "«creates»", dashed=True))
    sp.append(arrow([apf["left"], (830, 600), (830, 600), aps["right"]], "«instantiates»", dashed=True))

    render_svg_to_png("\n".join(sp), wp, hp, os.path.join(mvc_dir, "DP_Applied_Design_Patterns.png"), title="Implemented Design Patterns Architecture: Singleton, Observer, Strategy & Factory Method")


# ------------------------------------------------------------------
# 3. BONUS: OBJECT DIAGRAMS (OBJ1, OBJ2) & COMMUNICATION DIAGRAMS (COMM1-3)
# ------------------------------------------------------------------
def gen_bonus_diagrams():
    b_dir = os.path.join(BASE, "06_Additional_UML_Diagrams_Bonus")

    # OBJ1: Active Checkout Snapshot (Lecture 7)
    w, h = 1360, 740
    s = []
    o_cust, a_cust = obj_box(40, 40, 270, "sara : Customer", ["userId = 1", "fullName = \"Sara Ahmed\"", "email = \"customer@freshcart.eg\"", "preferredLanguage = \"en\""], "#dcfce7")
    o_addr, a_addr = obj_box(40, 260, 270, "homeAddr : Address", ["addressId = 1", "label = \"Home\"", "street = \"14 El-Tahrir St, Dokki\"", "city = \"Giza\"", "isDefault = true"])
    o_cart, a_cart = obj_box(380, 40, 260, "saraCart : ShoppingCart", ["cartId = 1", "userId = 1", "subtotal = 105.00 EGP"])
    o_ci, a_ci = obj_box(700, 40, 250, "item1 : CartItem", ["cartItemId = 1", "quantity = 3", "lineTotal = 105.00 EGP"])
    o_prod, a_prod = obj_box(1020, 40, 290, "tomatoes : Product", ["productId = 1", "nameEn = \"Organic Vine Tomatoes\"", "discountPrice = 35.00 EGP", "stockQuantity = 48 -> 45"])
    o_ord, a_ord = obj_box(380, 270, 310, "ord1004 : Order", ["orderNumber = \"ORD-20261216-1004\"", "status = \"Confirmed\"", "subtotal = 105.00", "discountAmount = 10.50 (WELCOME10)", "taxAmount = 13.23 (14% VAT)", "deliveryFee = 25.00", "totalAmount = 132.73 EGP"], "#fef3c7")
    o_pay, a_pay = obj_box(760, 290, 280, "pay1004 : Payment", ["method = \"CreditCard\"", "amount = 132.73 EGP", "status = \"Paid\"", "gatewayTxId = \"TX-CC-89AF12\""], "#dbeafe")
    o_inv, a_inv = obj_box(760, 500, 280, "inv1004 : Invoice", ["invoiceNumber = \"INV-20261216-1004\"", "totalAmount = 132.73 EGP"], "#f3e8ff")
    o_promo, a_promo = obj_box(380, 530, 290, "welcome10 : Promotion", ["code = \"WELCOME10\"", "discountType = \"PERCENTAGE\"", "discountValue = 10.00%"])
    o_slot, a_slot = obj_box(40, 520, 270, "slot1 : DeliveryTimeSlot", ["slotDate = \"2026-12-16\"", "window = \"12:00 - 14:00\"", "currentOrders = 4 / 25"])

    s.extend([o_cust, o_addr, o_cart, o_ci, o_prod, o_ord, o_pay, o_inv, o_promo, o_slot])
    # Object Links (plain solid lines without arrowheads per Lecture 7)
    s.append(arrow([a_cust["bottom"], a_addr["top"]], "has", marker_end=""))
    s.append(arrow([a_cust["right"], a_cart["left"]], "owns", marker_end=""))
    s.append(arrow([a_cart["right"], a_ci["left"]], "contains", marker_end=""))
    s.append(arrow([a_ci["right"], a_prod["left"]], "refers to", marker_end=""))
    s.append(arrow([a_cust["right"], a_ord["left"]], "places", marker_end=""))
    s.append(arrow([a_slot["right"], a_ord["left"]], "schedules", marker_end=""))
    s.append(arrow([a_ord["bottom"], a_promo["top"]], "applies", marker_end=""))
    s.append(arrow([a_ord["right"], a_pay["left"]], "paid by", marker_end=""))
    s.append(arrow([a_ord["right"], a_inv["left"]], "billed by", marker_end=""))
    render_svg_to_png("\n".join(s), w, h, os.path.join(b_dir, "OBJ1_Active_Checkout_Snapshot.png"), title="Object Diagram 1: Runtime Snapshot of Active Customer Checkout (Lecture 7 Notation)")

    # OBJ2: Order Delivery & Support Snapshot
    w2, h2 = 1320, 680
    s2 = []
    o2_ord, a2_ord = obj_box(40, 40, 290, "ord1002 : Order", ["orderNumber = \"ORD-20261216-1002\"", "status = \"OutForDelivery\"", "paymentMethod = \"CashOnDelivery\"", "totalAmount = 144.70 EGP"], "#fef3c7")
    o2_vend, a2_vend = obj_box(40, 290, 290, "nileOrganic : Vendor", ["vendorId = 2", "storeName = \"Nile Organic Market\"", "rating = 4.85"])
    o2_del, a2_del = obj_box(430, 40, 320, "del2 : Delivery", ["deliveryId = 2", "status = \"OutForDelivery\"", "currentLat = 30.041200", "currentLng = 31.224800", "eta = \"12 mins\""], "#dbeafe")
    o2_drv, a2_drv = obj_box(840, 40, 310, "karim : DeliveryAgent", ["agentId = 4", "fullName = \"Karim Hassan\"", "vehicleType = \"Motorcycle\"", "licensePlate = \"CA-4821-EG\""], "#dcfce7")
    o2_tkt, a2_tkt = obj_box(430, 310, 330, "tkt1 : SupportTicket", ["ticketNumber = \"TKT-2026-0001\"", "ticketType = \"OrderIssue\"", "issueCategory = \"LateDelivery\"", "status = \"InProgress\""], "#fff1f2")
    o2_resp, a2_resp = obj_box(850, 310, 330, "resp1 : TicketResponse", ["responseId = 1", "responderId = 5 (Admin)", "responseText = \"Insulated cooler bag dispatched.\""], "#f3e8ff")
    o2_notif, a2_notif = obj_box(430, 515, 340, "n2 : Notification", ["channel = \"Push\"", "type = \"DELIVERY_UPDATED\"", "title = \"Order Out for Delivery\""])

    s2.extend([o2_ord, o2_vend, o2_del, o2_drv, o2_tkt, o2_resp, o2_notif])
    s2.append(arrow([a2_ord["bottom"], a2_vend["top"]], "fulfilled by", marker_end=""))
    s2.append(arrow([a2_ord["right"], a2_del["left"]], "delivered via", marker_end=""))
    s2.append(arrow([a2_del["right"], a2_drv["left"]], "assigned to", marker_end=""))
    s2.append(arrow([a2_ord["right"], a2_tkt["left"]], "referenced by", marker_end=""))
    s2.append(arrow([a2_tkt["right"], a2_resp["left"]], "has response", marker_end=""))
    s2.append(arrow([a2_del["bottom"], a2_notif["top"]], "triggers", marker_end=""))
    render_svg_to_png("\n".join(s2), w2, h2, os.path.join(b_dir, "OBJ2_Order_Delivery_and_Support_Snapshot.png"), title="Object Diagram 2: Runtime Snapshot of Live Delivery & Customer Support")

    # Communication Diagrams (Tutorial 7 Rules: underlined obj : Class, links + numbered arrows)
    def draw_comm(nodes_def, links_def, msgs_def, out_path, title, cw=1280, ch=680):
        cs = []
        ancs = {}
        for nid, nx, ny, nw, ntitle, nfill in nodes_def:
            bx, ba = obj_box(nx, ny, nw, ntitle, [], nfill)
            cs.append(bx)
            ancs[nid] = ba
        for u, v, s1, s2 in links_def:
            p1, p2 = ancs[u][s1], ancs[v][s2]
            cs.append(f'<line x1="{p1[0]}" y1="{p1[1]}" x2="{p2[0]}" y2="{p2[1]}" stroke="#475569" stroke-width="1.8"/>')
        for u, v, s1, s2, lbl, dx, dy in msgs_def:
            p1, p2 = ancs[u][s1], ancs[v][s2]
            mx, my = (p1[0] + p2[0]) / 2 + dx, (p1[1] + p2[1]) / 2 + dy
            ux, uy = p2[0] - p1[0], p2[1] - p1[1]
            ln = max(1.0, (ux**2 + uy**2) ** 0.5)
            ux, uy = ux / ln * 24, uy / ln * 24
            is_vertical = abs(p2[1] - p1[1]) > abs(p2[0] - p1[0]) * 1.4
            if is_vertical:
                # Place arrow to the left of the text label on vertical links
                pill_w = len(lbl) * 6.3 + 14
                ax_cx = mx - pill_w / 2 - 16
                ax1, ay1 = ax_cx - ux / 2, my - 5 - uy / 2
                ax2, ay2 = ax_cx + ux / 2, my - 5 + uy / 2
            else:
                ax1, ay1 = mx - ux / 2, my - 22 - uy / 2
                ax2, ay2 = mx + ux / 2, my - 22 + uy / 2
            cs.append(f'<rect x="{mx - len(lbl)*3.15 - 7}" y="{my - 13}" width="{len(lbl)*6.3 + 14}" height="17" rx="3" fill="#ffffff" fill-opacity="0.96" stroke="#cbd5e1" stroke-width="0.8"/>')
            cs.append(f'<text x="{mx}" y="{my - 1}" text-anchor="middle" font-family="Consolas, monospace" font-size="10.5" font-weight="700" fill="#0f766e">{esc(lbl)}</text>')
            cs.append(f'<line x1="{ax1}" y1="{ay1}" x2="{ax2}" y2="{ay2}" stroke="#0f172a" stroke-width="1.8" marker-end="url(#arrow-filled)"/>')
        render_svg_to_png("\n".join(cs), cw, ch, out_path, title=title)

    draw_comm(
        [
            ("c", 40, 260, 175, "c : Customer", "#dcfce7"),
            ("ctrl", 300, 260, 225, "ctrl : CheckoutController", "#dbeafe"),
            ("svc", 620, 260, 220, "svc : CheckoutService", "#fef3c7"),
            ("cart", 620, 40, 220, "cart : CartService", "#ffffff"),
            ("fac", 960, 70, 265, "pf : PaymentProcessorFactory", "#f3e8ff"),
            ("db", 960, 260, 265, "db : DatabaseManager", "#f0fdfa"),
            ("evt", 620, 480, 240, "events : EventManager", "#fff1f2"),
        ],
        [
            ("c", "ctrl", "right", "left"),
            ("ctrl", "svc", "right", "left"),
            ("svc", "cart", "top", "bottom"),
            ("svc", "fac", "right", "left"),
            ("svc", "db", "right", "left"),
            ("svc", "evt", "bottom", "top"),
        ],
        [
            ("c", "ctrl", "right", "left", "1: submitCheckout()", 0, -10),
            ("ctrl", "svc", "right", "left", "1.1: placeOrder()", 0, -10),
            ("svc", "cart", "top", "bottom", "1.1.1: getCartSummary()", -115, 0),
            ("svc", "fac", "right", "left", "1.1.2: create(method).pay()", 30, -28),
            ("svc", "db", "right", "left", "1.1.3: insertOrderAndInvoice()", 0, -10),
            ("svc", "evt", "bottom", "top", "1.1.4: notify(ORDER_PLACED, STOCK)", 125, 0),
        ],
        os.path.join(b_dir, "COMM1_Place_Order_and_Payment.png"),
        "Communication Diagram 1: Place Order, Strategy Payment & Observer Events (Tutorial 7)",
        cw=1280, ch=570,
    )

    draw_comm(
        [
            ("v", 40, 80, 180, "v : Vendor", "#dcfce7"),
            ("adm", 40, 400, 195, "adm : Administrator", "#dcfce7"),
            ("vs", 340, 80, 210, "vs : VendorService", "#fef3c7"),
            ("as", 340, 400, 235, "as : AdminSupportService", "#fef3c7"),
            ("ds", 680, 240, 220, "ds : DeliveryService", "#dbeafe"),
            ("drv", 1010, 240, 210, "drv : DeliveryAgent", "#dcfce7"),
            ("db", 680, 440, 220, "db : DatabaseManager", "#f0fdfa"),
        ],
        [
            ("v", "vs", "right", "left"),
            ("adm", "as", "right", "left"),
            ("as", "ds", "right", "left"),
            ("drv", "ds", "left", "right"),
            ("vs", "db", "bottom", "top"),
            ("ds", "db", "bottom", "top"),
        ],
        [
            ("v", "vs", "right", "left", "1: acceptAndMarkReady()", 0, -10),
            ("adm", "as", "right", "left", "2: assignDelivery(orderId, agentId)", 0, -10),
            ("as", "ds", "right", "left", "2.1: queueAssignedOrder()", -20, -15),
            ("drv", "ds", "left", "right", "3: updateStatus(OutForDelivery->Delivered)", 0, -12),
            ("ds", "db", "bottom", "top", "3.1: updateOrder & settleCOD()", 115, 0),
        ],
        os.path.join(b_dir, "COMM2_Order_Fulfilment_and_Delivery.png"),
        "Communication Diagram 2: Vendor Fulfilment, Admin Dispatch & Delivery Tracking",
        cw=1260, ch=540,
    )

    draw_comm(
        [
            ("c", 40, 230, 175, "c : Customer", "#dcfce7"),
            ("oc", 300, 230, 215, "oc : OrdersController", "#dbeafe"),
            ("os", 610, 230, 210, "os : OrderService", "#fef3c7"),
            ("pf", 920, 60, 260, "pf : PaymentProcessorFactory", "#f3e8ff"),
            ("db", 920, 230, 240, "db : DatabaseManager", "#f0fdfa"),
            ("ev", 610, 430, 220, "events : EventManager", "#fff1f2"),
        ],
        [
            ("c", "oc", "right", "left"),
            ("oc", "os", "right", "left"),
            ("os", "pf", "right", "left"),
            ("os", "db", "right", "left"),
            ("os", "ev", "bottom", "top"),
        ],
        [
            ("c", "oc", "right", "left", "1: cancelOrder(id, reason)", 0, -10),
            ("oc", "os", "right", "left", "1.1: cancel_order()", 0, -10),
            ("os", "pf", "right", "left", "1.1.1: create(method).refund()", -15, -24),
            ("os", "db", "right", "left", "1.1.2: restoreStock & insertRefund", 0, -10),
            ("os", "ev", "bottom", "top", "1.1.3: notify(REFUND_PROCESSED)", 110, 0),
        ],
        os.path.join(b_dir, "COMM3_Cancel_Order_and_Refund.png"),
        "Communication Diagram 3: Order Cancellation, Stock Restore & Automated Refund",
        cw=1240, ch=520,
    )


# ------------------------------------------------------------------
# 4. JIRA SCRUM BOARD OVERVIEW VISUAL
# ------------------------------------------------------------------
def gen_jira_board():
    out = os.path.join(BASE, "01_SRS_and_Jira", "Jira_Scrum_Board_Overview.png")
    w, h = 1420, 680
    svg = []
    cols = [
        ("TO DO / BACKLOG (0)", "#f1f5f9", "#475569", []),
        ("IN PROGRESS (0)", "#eff6ff", "#1d4ed8", []),
        ("IN REVIEW / QA (0)", "#fef3c7", "#b45309", []),
        ("DONE — PHASE 2 VERIFIED (28 Stories / 8 Epics)", "#ecfdf5", "#047857", [
            ("FC-1..FC-4", "Epic 1: Auth, OTP, Lockout & RBAC", "Sprint 1 • 16 pts"),
            ("FC-5..FC-8", "Epic 2: Catalogue, Search, Allergens & Reviews", "Sprint 1 • 15 pts"),
            ("FC-9..FC-11", "Epic 3: Persistent Cart & Auto Tax/Delivery", "Sprint 2 • 11 pts"),
            ("FC-12..FC-15", "Epic 4: Checkout, Strategy Pay, Promo & Invoice", "Sprint 2 • 18 pts"),
            ("FC-16..FC-18", "Epic 5: Order Tracking, Reorder & Refund", "Sprint 3 • 14 pts"),
            ("FC-19..FC-21", "Epic 6: Vendor Hub, Auto Out-of-Stock & Alerts", "Sprint 3 • 13 pts"),
            ("FC-22..FC-24", "Epic 7: Admin Dispatch & Courier GPS Tracking", "Sprint 3 • 13 pts"),
            ("FC-25..FC-28", "Epic 8: Reports Factory, Tickets, RTL & QA", "Sprint 4 • 18 pts"),
        ]),
    ]
    # Better 4-column board layout grouped by Sprint 1..4 all in DONE status + Sprint Summary
    sprints = [
        ("SPRINT 1 — Foundation & Discovery (DONE)", "#0f766e", [
            ("FC-1", "User Register + Law 151 Consent (FR-1)", "5 pts • Done"),
            ("FC-2", "OTP Verify & Password Reset (FR-2,4)", "5 pts • Done"),
            ("FC-3", "Login, RBAC & 5-Attempt Lockout (FR-3)", "5 pts • Done"),
            ("FC-4", "Profile, RTL Switch & Addresses (FR-5)", "3 pts • Done"),
            ("FC-5", "Bilingual Categories & Search (FR-6,7)", "5 pts • Done"),
            ("FC-6", "Filter, Sort, Allergens & Reviews (FR-8..10)", "5 pts • Done"),
        ]),
        ("SPRINT 2 — Cart, Checkout & Payments (DONE)", "#1d4ed8", [
            ("FC-7", "Persistent Shopping Cart CRUD (FR-11..14)", "5 pts • Done"),
            ("FC-8", "Address & Delivery Time Slots (FR-15,16)", "3 pts • Done"),
            ("FC-9", "Promo Discount Strategy Engine (FR-17)", "5 pts • Done"),
            ("FC-10", "Payment Strategy & Factory (FR-20..22)", "8 pts • Done"),
            ("FC-11", "Electronic Tax Invoice & Order ID (FR-19,23)", "5 pts • Done"),
        ]),
        ("SPRINT 3 — Fulfillment, Vendor & Courier (DONE)", "#b45309", [
            ("FC-12", "Order History, Track & Reorder (FR-25,27)", "5 pts • Done"),
            ("FC-13", "Cancel Pre-Dispatch & Refund (FR-24,28)", "5 pts • Done"),
            ("FC-14", "Vendor Products & Order Accept/Reject", "5 pts • Done"),
            ("FC-15", "Auto Out-of-Stock & Low-Stock Observer", "5 pts • Done"),
            ("FC-16", "Admin Dispatch & Courier GPS/COD (FR-29..31)", "8 pts • Done"),
        ]),
        ("SPRINT 4 — Admin, Support, RTL & QA (DONE)", "#7e22ce", [
            ("FC-17", "Admin Users, Categories & Promos (FR-36..38)", "5 pts • Done"),
            ("FC-18", "ReportGeneratorFactory & CSV (FR-39)", "5 pts • Done"),
            ("FC-19", "Support Tickets & Responses (FR-40,41)", "5 pts • Done"),
            ("FC-20", "Bootstrap 5.3 Mobile & Arabic RTL (NFR-17,21)", "5 pts • Done"),
            ("FC-21", "36 Pytest Cases, Video & Poster QA", "8 pts • Done"),
        ]),
    ]
    for idx, (stitle, scolor, cards) in enumerate(sprints):
        cx = 25 + idx * 345
        svg.append(f'<rect x="{cx}" y="20" width="328" height="635" rx="10" fill="#f8fafc" stroke="{scolor}" stroke-width="1.6"/>')
        svg.append(f'<rect x="{cx}" y="20" width="328" height="40" rx="10" fill="{scolor}"/>')
        svg.append(f'<text x="{cx + 164}" y="45" text-anchor="middle" font-family="Segoe UI" font-size="12" font-weight="700" fill="#ffffff">{esc(stitle)}</text>')
        for ci, (ckey, csum, cmeta) in enumerate(cards):
            cy = 76 + ci * 92
            svg.append(f'<rect x="{cx + 14}" y="{cy}" width="300" height="80" rx="8" fill="#ffffff" stroke="#cbd5e1" stroke-width="1.2" filter="url(#shadow)"/>')
            svg.append(f'<rect x="{cx + 24}" y="{cy + 12}" width="48" height="18" rx="4" fill="{scolor}"/>')
            svg.append(f'<text x="{cx + 48}" y="{cy + 25}" text-anchor="middle" font-family="Consolas" font-size="10.5" font-weight="700" fill="#ffffff">{esc(ckey)}</text>')
            svg.append(f'<text x="{cx + 80}" y="{cy + 25}" font-family="Segoe UI" font-size="10.5" font-weight="700" fill="#047857">&#10003; {esc(cmeta)}</text>')
            svg.append(f'<text x="{cx + 24}" y="{cy + 50}" font-family="Segoe UI" font-size="11.5" font-weight="600" fill="#0f172a">{esc(csum)}</text>')
            svg.append(f'<text x="{cx + 24}" y="{cy + 68}" font-family="Segoe UI" font-size="10" fill="#64748b">Status: DONE &bull; Linked to IEEE SRS v2.0 &amp; Pytest</text>')
    render_svg_to_png("\n".join(svg), w, h, out, title="Jira Scrum Roadmap & 4-Sprint Delivery Board (FreshCart Project FC)")


if __name__ == "__main__":
    gen_architecture()
    gen_mvc_and_patterns()
    gen_bonus_diagrams()
    gen_jira_board()
    print("PART2_DIAGRAMS_DONE")
