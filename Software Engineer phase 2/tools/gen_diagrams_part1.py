"""Generate Updated Phase 1 Diagrams (AD12, 24-Table ERD v2, CD1/CD2 Updated) + SSDs (1-4) + Sequence Diagrams (1-6)."""

from __future__ import annotations

import os
import sys

sys.path.insert(0, os.path.dirname(__file__))

from diagram_engine import draw_sequence_diagram, erd_table_box, esc, render_svg_to_png, uml_class_box

BASE = r"c:\Users\PC\Desktop\ECU\Software Engineering_\Project\Software Engineer phase 2"


def line_conn(x1, y1, x2, y2, label="", m1="", m2="", marker_end="", marker_start="", dashed=False, label_dx=0, label_dy=-8):
    dash = ' stroke-dasharray="6,4"' if dashed else ""
    ms = f' marker-start="url(#{marker_start})"' if marker_start else ""
    me = f' marker-end="url(#{marker_end})"' if marker_end else ""
    parts = [f'<path d="M {x1} {y1} L {x2} {y2}" fill="none" stroke="#334155" stroke-width="1.5"{dash}{ms}{me}/>']
    if label:
        mx, my = (x1 + x2) / 2 + label_dx, (y1 + y2) / 2 + label_dy
        parts.append(f'<rect x="{mx - len(label)*3.2 - 4}" y="{my - 11}" width="{len(label)*6.4 + 8}" height="14" fill="#ffffff" fill-opacity="0.9"/>')
        parts.append(f'<text x="{mx}" y="{my}" text-anchor="middle" font-family="Segoe UI, Arial" font-size="10" font-style="italic" fill="#0f766e">{esc(label)}</text>')
    if m1:
        parts.append(f'<text x="{x1 + (10 if x2>=x1 else -14)}" y="{y1 + (14 if y2>y1 else -6)}" font-family="Consolas" font-size="10" font-weight="700" fill="#1e293b">{esc(m1)}</text>')
    if m2:
        parts.append(f'<text x="{x2 + (-18 if x2>=x1 else 8)}" y="{y2 + (-6 if y2>y1 else 14)}" font-family="Consolas" font-size="10" font-weight="700" fill="#1e293b">{esc(m2)}</text>')
    return "\n".join(parts)


def ortho_conn(pts, label="", marker_end="", marker_start="", dashed=False, color="#334155", label_idx=1):
    d = "M " + " L ".join(f"{p[0]} {p[1]}" for p in pts)
    dash = ' stroke-dasharray="6,4"' if dashed else ""
    ms = f' marker-start="url(#{marker_start})"' if marker_start else ""
    me = f' marker-end="url(#{marker_end})"' if marker_end else ""
    parts = [f'<path d="{d}" fill="none" stroke="{color}" stroke-width="1.5"{dash}{ms}{me}/>']
    if label:
        p1, p2 = pts[min(label_idx, len(pts) - 2)], pts[min(label_idx + 1, len(pts) - 1)]
        mx, my = (p1[0] + p2[0]) / 2, (p1[1] + p2[1]) / 2 - 6
        parts.append(f'<rect x="{mx - len(label)*3.1 - 4}" y="{my - 10}" width="{len(label)*6.2 + 8}" height="13" fill="#ffffff" fill-opacity="0.92"/>')
        parts.append(f'<text x="{mx}" y="{my}" text-anchor="middle" font-family="Segoe UI, Arial" font-size="9.5" font-weight="600" fill="#0f766e">{esc(label)}</text>')
    return "\n".join(parts)


# ------------------------------------------------------------------
# 1. NEW AD12: Admin Manage Users, Categories & Vendors (FR-36, FR-37)
# ------------------------------------------------------------------
def gen_ad12():
    out = os.path.join(BASE, "02_Updated_Phase1_Diagrams", "Activity_Diagrams", "AD12_Admin_Manage_Users_Categories_Vendors.png")
    w, h = 980, 740
    svg = []
    # Swimlanes
    svg.append('<rect x="40" y="20" width="430" height="690" fill="#f8fafc" stroke="#334155" stroke-width="1.6"/>')
    svg.append('<rect x="470" y="20" width="470" height="690" fill="#ffffff" stroke="#334155" stroke-width="1.6"/>')
    svg.append('<rect x="40" y="20" width="430" height="36" fill="#0f766e" stroke="#334155" stroke-width="1.6"/>')
    svg.append('<rect x="470" y="20" width="470" height="36" fill="#1e293b" stroke="#334155" stroke-width="1.6"/>')
    svg.append('<text x="255" y="43" text-anchor="middle" font-family="Segoe UI" font-size="14" font-weight="700" fill="#ffffff">Administrator</text>')
    svg.append('<text x="705" y="43" text-anchor="middle" font-family="Segoe UI" font-size="14" font-weight="700" fill="#ffffff">System (FreshCart Admin Service)</text>')

    def action(cx, cy, txt, bw=210, bh=44):
        return (f'<rect x="{cx - bw/2}" y="{cy - bh/2}" width="{bw}" height="{bh}" rx="18" fill="#e0f2fe" stroke="#0f172a" stroke-width="1.5"/>'
                f'<text x="{cx}" y="{cy + 4}" text-anchor="middle" font-family="Segoe UI" font-size="11.5" font-weight="600" fill="#0f172a">{esc(txt)}</text>')

    def diamond(cx, cy, rx=30, ry=24):
        return f'<polygon points="{cx},{cy-ry} {cx+rx},{cy} {cx},{cy+ry} {cx-rx},{cy}" fill="#fef3c7" stroke="#b45309" stroke-width="1.6"/>'

    # Initial node
    svg.append('<circle cx="255" cy="92" r="11" fill="#0f172a"/>')
    svg.append(action(255, 155, "Open Admin Console (RBAC Verified)"))
    svg.append(ortho_conn([(255, 103), (255, 133)], marker_end="arrow-filled"))

    svg.append(action(705, 155, "Load Users, Vendors & Categories"))
    svg.append(ortho_conn([(360, 155), (600, 155)], marker_end="arrow-filled"))

    # Decision: Action Type
    svg.append(diamond(255, 250, 75, 28))
    svg.append('<text x="255" y="254" text-anchor="middle" font-family="Segoe UI" font-size="11" font-weight="700" fill="#78350f">Select Task?</text>')
    svg.append(ortho_conn([(705, 177), (705, 210), (255, 210), (255, 222)], marker_end="arrow-filled"))

    # Branch 1: User Account
    svg.append(action(145, 345, "Suspend / Activate / Delete User", 190, 44))
    svg.append(ortho_conn([(180, 250), (145, 250), (145, 323)], label="[Manage User]", marker_end="arrow-filled", label_idx=0))
    svg.append(action(590, 345, "Update User Status & Guard Self-Lock", 220, 44))
    svg.append(ortho_conn([(240, 345), (480, 345)], marker_end="arrow-filled"))

    # Branch 2: Category / Vendor
    svg.append(action(365, 430, "Add Category or Toggle Vendor", 195, 44))
    svg.append(ortho_conn([(330, 250), (365, 250), (365, 408)], label="[Category/Vendor]", marker_end="arrow-filled", label_idx=0))
    svg.append(action(810, 430, "Validate & Persist Category / Store", 220, 44))
    svg.append(ortho_conn([(463, 430), (700, 430)], marker_end="arrow-filled"))

    # Merge + Fork for Notification/Audit
    svg.append('<rect x="570" y="510" width="270" height="7" fill="#0f172a"/>')  # Fork bar
    svg.append(ortho_conn([(590, 367), (590, 510)], marker_end="arrow-filled"))
    svg.append(ortho_conn([(810, 452), (810, 510)], marker_end="arrow-filled"))

    svg.append(action(590, 575, "Record Audit Log Entry (NFR-27)", 200, 40))
    svg.append(action(820, 575, "Refresh Admin Dashboard KPIs", 195, 40))
    svg.append(ortho_conn([(590, 517), (590, 555)], marker_end="arrow-filled"))
    svg.append(ortho_conn([(820, 517), (820, 555)], marker_end="arrow-filled"))

    # Join bar
    svg.append('<rect x="570" y="630" width="270" height="7" fill="#0f172a"/>')
    svg.append(ortho_conn([(590, 595), (590, 630)], marker_end="arrow-filled"))
    svg.append(ortho_conn([(820, 595), (820, 630)], marker_end="arrow-filled"))

    # Final node
    svg.append('<circle cx="705" cy="676" r="14" fill="none" stroke="#0f172a" stroke-width="2.2"/>')
    svg.append('<circle cx="705" cy="676" r="8" fill="#0f172a"/>')
    svg.append(ortho_conn([(705, 637), (705, 662)], marker_end="arrow-filled"))

    render_svg_to_png("\n".join(svg), w, h, out, title="Activity Diagram 12: Administrator Manage Users, Categories & Vendors (FR-36, FR-37)")


# ------------------------------------------------------------------
# 2. UPDATED 24-TABLE ERD v2 (Fixes Phase 1 missing 7 tables!)
# ------------------------------------------------------------------
def gen_erd_v2():
    out = os.path.join(BASE, "02_Updated_Phase1_Diagrams", "Database_Specification_Updated", "ERD_Relational_Schema_v2.png")
    w, h = 2220, 1480
    svg = []

    # Band labels for crystal-clear visual grouping across all 24 tables
    bands = [
        (20, 18, 2180, 360, "Band 1: Users, Role Specializations, Verification, Addresses & Notifications (7 Tables)", "#f0fdfa", "#0f766e"),
        (20, 395, 2180, 330, "Band 2: Product Catalogue, Categories, Images, Reviews & Shopping Cart (6 Tables)", "#eff6ff", "#1d4ed8"),
        (20, 745, 2180, 355, "Band 3: Orders, Time Slots, Promotions, Payments, Invoices & Refunds (7 Tables)", "#fffbeb", "#b45309"),
        (20, 1120, 2180, 330, "Band 4: Delivery Logistics, Customer Support & Security Audit Logs (4 Tables)", "#faf5ff", "#7e22ce"),
    ]
    for bx, by, bw, bh, blabel, bfill, bstroke in bands:
        svg.append(f'<rect x="{bx}" y="{by}" width="{bw}" height="{bh}" rx="10" fill="{bfill}" stroke="{bstroke}" stroke-width="1.4" stroke-dasharray="8,4"/>')
        svg.append(f'<text x="{bx + 16}" y="{by + 20}" font-family="Segoe UI" font-size="13" font-weight="700" fill="{bstroke}">{esc(blabel)}</text>')

    tables = [
        # Band 1 (y=54) — generous ~55px horizontal gap between boxes
        (40, 54, 250, "users", [("PK", "user_id", "INT"), ("UQ", "email", "VARCHAR"), ("UQ", "phone", "VARCHAR"), ("", "password_hash", "VARCHAR"), ("", "role", "ENUM"), ("", "preferred_lang", "VARCHAR"), ("", "status", "VARCHAR"), ("", "is_verified", "BOOL"), ("", "failed_attempts", "INT"), ("", "locked_until", "TIMESTAMP")], "#0f766e"),
        (345, 54, 235, "customers", [("PK/FK", "customer_id", "INT"), ("", "consent_given_at", "TIMESTAMP")], "#0f766e"),
        (635, 54, 245, "vendors", [("PK/FK", "vendor_id", "INT"), ("", "store_name", "VARCHAR"), ("", "business_license", "VARCHAR"), ("", "rating", "DECIMAL"), ("", "is_active", "BOOL")], "#0f766e"),
        (935, 54, 250, "delivery_agents", [("PK/FK", "agent_id", "INT"), ("", "vehicle_type", "VARCHAR"), ("", "license_plate", "VARCHAR"), ("", "current_lat/lng", "DECIMAL"), ("", "is_available", "BOOL"), ("", "active_deliveries", "INT")], "#0f766e"),
        (1240, 54, 260, "verification_codes", [("PK", "code_id", "INT"), ("FK", "user_id", "INT"), ("", "code_hash", "VARCHAR"), ("", "channel", "ENUM"), ("", "purpose", "ENUM"), ("", "expires_at", "TIMESTAMP"), ("", "used_at", "TIMESTAMP")], "#0f766e"),
        (1555, 54, 270, "addresses", [("PK", "address_id", "INT"), ("FK", "user_id", "INT"), ("", "label", "VARCHAR"), ("", "street", "VARCHAR"), ("", "city / state", "VARCHAR"), ("", "lat / lng", "DECIMAL"), ("", "is_default", "BOOL")], "#0f766e"),
        (1880, 54, 285, "notifications", [("PK", "notification_id", "INT"), ("FK", "user_id", "INT"), ("", "channel", "ENUM"), ("", "notification_type", "VARCHAR"), ("", "title", "VARCHAR"), ("", "is_read", "BOOL"), ("", "sent_at", "TIMESTAMP")], "#0f766e"),

        # Band 2 (y=430)
        (40, 430, 265, "categories", [("PK", "category_id", "INT"), ("FK", "parent_id", "INT NULL"), ("", "name_en", "VARCHAR"), ("", "name_ar", "VARCHAR"), ("", "display_order", "INT"), ("", "is_active", "BOOL")], "#1d4ed8"),
        (375, 430, 325, "products", [("PK", "product_id", "INT"), ("FK", "vendor_id", "INT"), ("FK", "category_id", "INT"), ("", "name_en / name_ar", "VARCHAR"), ("", "price / discount", "DECIMAL"), ("", "stock_quantity", "INT"), ("", "low_stock_thresh", "INT"), ("", "is_out_of_stock", "BOOL"), ("", "allergens / expiry", "TEXT/DATE"), ("", "avg_rating", "DECIMAL")], "#1d4ed8"),
        (770, 430, 270, "product_images", [("PK", "image_id", "INT"), ("FK", "product_id", "INT"), ("", "image_url", "VARCHAR"), ("", "display_order", "INT")], "#1d4ed8"),
        (1110, 430, 290, "product_reviews", [("PK", "review_id", "INT"), ("FK", "product_id", "INT"), ("FK", "user_id", "INT"), ("FK", "order_id", "INT"), ("", "rating", "INT (1..5)"), ("", "comment", "TEXT")], "#1d4ed8"),
        (1470, 430, 280, "shopping_carts", [("PK", "cart_id", "INT"), ("FK/UQ", "user_id", "INT"), ("", "created_at", "TIMESTAMP"), ("", "updated_at", "TIMESTAMP")], "#1d4ed8"),
        (1820, 430, 295, "cart_items", [("PK", "cart_item_id", "INT"), ("FK", "cart_id", "INT"), ("FK", "product_id", "INT"), ("", "quantity", "INT"), ("", "added_at", "TIMESTAMP")], "#1d4ed8"),

        # Band 3 (y=780)
        (40, 780, 255, "delivery_time_slots", [("PK", "slot_id", "INT"), ("", "slot_date", "DATE"), ("", "start / end_time", "TIME"), ("", "max_orders", "INT"), ("", "current_orders", "INT"), ("", "is_active", "BOOL")], "#b45309"),
        (355, 780, 265, "promotions", [("PK", "promo_id", "INT"), ("UQ", "code", "VARCHAR"), ("", "discount_type", "ENUM"), ("", "discount_value", "DECIMAL"), ("", "min_order_amt", "DECIMAL"), ("", "start / end_date", "DATE"), ("FK", "created_by", "INT")], "#b45309"),
        (680, 780, 300, "orders", [("PK", "order_id", "INT"), ("UQ", "order_number", "VARCHAR"), ("FK", "customer_id", "INT"), ("FK", "vendor_id", "INT"), ("FK", "address_id", "INT"), ("FK", "slot_id", "INT"), ("FK", "promo_id", "INT NULL"), ("", "status / payment_st", "VARCHAR"), ("", "subtotal/tax/total", "DECIMAL"), ("", "placed_at", "TIMESTAMP")], "#b45309"),
        (1040, 780, 265, "order_items", [("PK", "order_item_id", "INT"), ("FK", "order_id", "INT"), ("FK", "product_id", "INT"), ("", "product_name_snap", "VARCHAR"), ("", "unit_price / qty", "DEC/INT"), ("", "line_total", "DECIMAL")], "#b45309"),
        (1365, 780, 265, "payments", [("PK", "payment_id", "INT"), ("FK/UQ", "order_id", "INT"), ("", "method / status", "VARCHAR"), ("", "amount", "DECIMAL"), ("", "gateway_name", "VARCHAR"), ("", "gateway_tx_id", "VARCHAR"), ("", "paid_at", "TIMESTAMP")], "#b45309"),
        (1690, 780, 235, "invoices", [("PK", "invoice_id", "INT"), ("FK/UQ", "order_id", "INT"), ("UQ", "invoice_number", "VARCHAR"), ("", "subtotal / tax", "DECIMAL"), ("", "total_amount", "DECIMAL"), ("", "issued_at", "TIMESTAMP")], "#b45309"),
        (1975, 780, 210, "refunds", [("PK", "refund_id", "INT"), ("FK", "payment_id", "INT"), ("FK", "order_id", "INT"), ("", "amount", "DECIMAL"), ("", "status", "VARCHAR"), ("", "gateway_ref_id", "VARCHAR"), ("FK", "processed_by", "INT")], "#b45309"),

        # Band 4 (y=1155)
        (80, 1155, 380, "deliveries", [("PK", "delivery_id", "INT"), ("FK/UQ", "order_id", "INT"), ("FK", "delivery_agent_id", "INT"), ("FK", "assigned_by", "INT"), ("", "status", "ENUM"), ("", "current_lat / lng", "DECIMAL"), ("", "estimated_arrival_time", "TIMESTAMP"), ("", "delivered_at", "TIMESTAMP")], "#7e22ce"),
        (560, 1155, 420, "support_tickets", [("PK", "ticket_id", "INT"), ("UQ", "ticket_number", "VARCHAR"), ("FK", "user_id", "INT"), ("FK", "order_id", "INT NULL"), ("", "ticket_type / issue_cat", "ENUM"), ("", "subject / description", "TEXT"), ("", "status / priority", "ENUM"), ("FK", "assigned_to", "INT NULL")], "#7e22ce"),
        (1080, 1155, 390, "ticket_responses", [("PK", "response_id", "INT"), ("FK", "ticket_id", "INT"), ("FK", "responder_id", "INT"), ("", "response_text", "TEXT"), ("", "is_internal_note", "BOOL"), ("", "created_at", "TIMESTAMP")], "#7e22ce"),
        (1570, 1155, 480, "audit_logs", [("PK", "log_id", "INT"), ("FK", "user_id", "INT NULL"), ("", "action", "VARCHAR"), ("", "entity_name", "VARCHAR"), ("", "entity_id", "INT NULL"), ("", "ip_address", "VARCHAR"), ("", "details", "TEXT"), ("", "created_at", "TIMESTAMP")], "#7e22ce"),
    ]

    anchors = {}
    for tx, ty, tw, tname, cols, fill in tables:
        box_svg, anc = erd_table_box(tx, ty, tw, tname, cols, fill)
        svg.append(box_svg)
        anchors[tname] = anc

    # Clean non-overlapping orthogonal FK links
    links = [
        ("users", "customers", "1 : 0..1", "right", "left"),
        ("users", "vendors", "1 : 0..1", "bottom", "bottom"),
        ("users", "delivery_agents", "1 : 0..1", "bottom", "bottom"),
        ("users", "verification_codes", "1 : 0..*", "bottom", "bottom"),
        ("users", "addresses", "1 : 0..*", "bottom", "bottom"),
        ("users", "notifications", "1 : 0..*", "bottom", "bottom"),
        ("categories", "products", "1 : 0..*", "right", "left"),
        ("products", "product_images", "1 : 1..*", "right", "left"),
        ("products", "product_reviews", "1 : 0..*", "bottom", "bottom"),
        ("shopping_carts", "cart_items", "1 : 0..*", "right", "left"),
        ("delivery_time_slots", "orders", "1 : 0..*", "bottom", "bottom"),
        ("promotions", "orders", "0..1 : 0..*", "right", "left"),
        ("orders", "order_items", "1 : 1..*", "right", "left"),
        ("orders", "payments", "1 : 0..1", "bottom", "bottom"),
        ("orders", "invoices", "1 : 0..1", "bottom", "bottom"),
        ("payments", "refunds", "1 : 0..*", "top", "top"),
        ("support_tickets", "ticket_responses", "1 : 0..*", "right", "left"),
        ("orders", "deliveries", "1 : 0..1", "bottom", "top"),
        ("orders", "support_tickets", "0..1 : 0..*", "bottom", "top"),
    ]
    y_lane = 295
    for src, dst, card, side_a, side_b in links:
        a = anchors[src][side_a]
        b = anchors[dst][side_b]
        if side_a == "right" and side_b == "left":
            svg.append(line_conn(a[0], a[1], b[0], b[1], label=card))
        elif side_a == "bottom" and side_b == "top":
            mid_y = (a[1] + b[1]) / 2
            svg.append(ortho_conn([a, (a[0], mid_y), (b[0], mid_y), b], label=card))
        elif side_a == "bottom" and side_b == "bottom":
            y_lane += 13
            offset = (y_lane - 295) if a[1] < 380 else (24 if a[1] < 720 else (18 if src == "orders" and dst == "payments" else (34 if src == "orders" and dst == "invoices" else 50)))
            ly = max(a[1], b[1]) + offset
            svg.append(ortho_conn([a, (a[0], ly), (b[0], ly), b], label=card, color="#475569"))
        elif side_a == "top" and side_b == "top":
            ly = min(a[1], b[1]) - 18
            svg.append(ortho_conn([a, (a[0], ly), (b[0], ly), b], label=card, color="#b45309"))

    svg.append('<text x="1110" y="1470" text-anchor="middle" font-family="Segoe UI" font-size="12" font-weight="600" fill="#334155">Complete 24-Table 3NF Relational Schema (Phase 2 Updated — Includes All 7 Previously Omitted Tables: customers, vendors, delivery_agents, notifications, product_images, ticket_responses, audit_logs)</text>')
    render_svg_to_png("\n".join(svg), w, h, out, title="Updated Database Entity-Relationship Diagram (ERD v2 — All 24 Tables in 3NF)")


# ------------------------------------------------------------------
# 3. UPDATED DOMAIN CLASS DIAGRAMS (CD1 & CD2 Updated)
# ------------------------------------------------------------------
def gen_updated_class_diagrams():
    # CD1 Updated (adds ProductImage + full attributes synced with code)
    out1 = os.path.join(BASE, "02_Updated_Phase1_Diagrams", "Class_Diagram_Updated", "CD1_Updated_Users_Catalogue_Cart.png")
    w1, h1 = 1600, 960
    s1 = []
    b_user, a_user = uml_class_box(580, 20, 290, "User", ["- userId: int", "- fullName: String", "- email: String", "- phone: String", "- passwordHash: String", "- preferredLanguage: String", "- status: String", "- isVerified: boolean", "- failedAttempts: int", "- lockedUntil: DateTime"], ["+ register(): void", "+ verifyAccount(code: String): bool", "+ login(id: String, pwd: String): bool", "+ logout(): void", "+ resetPassword(): void", "+ updateProfile(): void"], stereotype="«abstract»", abstract=True, header_fill="#dcfce7")
    b_admin, a_admin = uml_class_box(60, 40, 260, "Administrator", ["- adminId: int"], ["+ manageUsers(): void", "+ manageCategories(): void", "+ manageVendors(): void", "+ assignOrder(o, a): void", "+ managePromotions(): void", "+ generateReport(type): Report", "+ respondToTicket(t): void"])
    b_da, a_da = uml_class_box(960, 40, 265, "DeliveryAgent", ["- agentId: int", "- vehicleType: String", "- licensePlate: String", "- currentLat/Lng: double", "- isAvailable: boolean"], ["+ viewAssignedOrders(): List", "+ updateDeliveryStatus(s): void", "+ shareLocation(): void"])
    b_vc, a_vc = uml_class_box(1300, 40, 250, "VerificationCode", ["- codeId: int", "- codeHash: String", "- channel: String", "- purpose: String", "- expiresAt: DateTime", "- usedAt: DateTime"], ["+ generate(): String", "+ verify(code: String): bool"])

    b_addr, a_addr = uml_class_box(40, 400, 240, "Address", ["- addressId: int", "- label: String", "- street: String", "- buildingNo: String", "- city: String", "- latitude/longitude: double", "- isDefault: boolean"], ["+ validate(): boolean", "+ setDefault(): void"])
    b_cust, a_cust = uml_class_box(360, 390, 280, "Customer", ["- consentGivenAt: DateTime"], ["+ browseProducts(): List", "+ searchProducts(kw): List", "+ placeOrder(): Order", "+ trackOrder(id): String", "+ cancelOrder(id): void", "+ submitReview(p, r, c): void", "+ createTicket(): SupportTicket"])
    b_rev, a_rev = uml_class_box(710, 410, 230, "ProductReview", ["- reviewId: int", "- rating: int", "- comment: String", "- createdAt: DateTime"], ["+ submit(): void"])
    b_prod, a_prod = uml_class_box(1010, 360, 270, "Product", ["- productId: int", "- nameEn / nameAr: String", "- brand: String", "- price / discountPrice: double", "- stockQuantity: int", "- lowStockThreshold: int", "- isOutOfStock: boolean", "- ingredients / nutrition: String", "- allergenInfo: String", "- expiryDate: Date", "- avgRating: double"], ["+ effectivePrice(): double", "+ isInStock(): boolean", "+ isLowStock(): boolean", "+ reduceStock(q: int): void"])
    b_pimg, a_pimg = uml_class_box(1335, 360, 220, "ProductImage", ["- imageId: int", "- imageUrl: String", "- displayOrder: int"], ["+ getUrl(): String"], header_fill="#fef3c7")
    b_vend, a_vend = uml_class_box(1335, 560, 240, "Vendor", ["- vendorId: int", "- storeName: String", "- businessLicense: String", "- rating: double", "- isActive: boolean"], ["+ addProduct(p): void", "+ editProduct(p): void", "+ updateStock(id, q): void", "+ acceptOrder(o): void", "+ rejectOrder(o): void"])

    b_cart, a_cart = uml_class_box(360, 690, 260, "ShoppingCart", ["- cartId: int", "- updatedAt: DateTime"], ["+ addItem(p, q): void", "+ updateQuantity(p, q): void", "+ removeItem(p): void", "+ calculateTotals(): double", "+ clear(): void"])
    b_citem, a_citem = uml_class_box(700, 720, 240, "CartItem", ["- cartItemId: int", "- quantity: int"], ["+ getLineTotal(): double"])
    b_cat, a_cat = uml_class_box(1030, 720, 240, "Category", ["- categoryId: int", "- nameEn: String", "- nameAr: String", "- isActive: boolean"], ["+ getProducts(): List"])

    s1.extend([b_user, b_admin, b_da, b_vc, b_addr, b_cust, b_rev, b_prod, b_pimg, b_vend, b_cart, b_citem, b_cat])
    # Inheritance
    s1.append(line_conn(a_admin["right"][0], a_admin["right"][1], a_user["left"][0], a_user["left"][1], marker_end="arrow-inherit"))
    s1.append(line_conn(a_da["left"][0], a_da["left"][1], a_user["right"][0], a_user["right"][1], marker_end="arrow-inherit"))
    s1.append(ortho_conn([a_cust["top"], (a_cust["top"][0], 335), (a_user["bottom"][0] - 40, 335), (a_user["bottom"][0] - 40, a_user["bottom"][1])], marker_end="arrow-inherit"))
    s1.append(ortho_conn([(a_vend["left"][0], 620), (1300, 620), (1300, 315), (a_user["bottom"][0] + 40, 315), (a_user["bottom"][0] + 40, a_user["bottom"][1])], marker_end="arrow-inherit"))
    # Associations & Compositions
    s1.append(line_conn(a_user["right"][0], 190, a_vc["left"][0], 150, label="has", m1="1", m2="0..*"))
    s1.append(line_conn(a_cust["left"][0], a_cust["left"][1], a_addr["right"][0], a_addr["right"][1], label="has", m1="1", m2="0..*", marker_start="diamond-comp"))
    s1.append(line_conn(a_cust["right"][0], a_cust["right"][1], a_rev["left"][0], a_rev["left"][1], label="writes", m1="1", m2="0..*"))
    s1.append(line_conn(a_rev["right"][0], a_rev["right"][1], a_prod["left"][0], a_rev["right"][1], label="for", m1="0..*", m2="1"))
    s1.append(line_conn(a_prod["right"][0], 430, a_pimg["left"][0], 430, label="has", m1="1", m2="1..*", marker_start="diamond-comp"))
    s1.append(line_conn(a_prod["right"][0], 580, a_vend["left"][0], 650, label="sold by", m1="0..*", m2="1"))
    s1.append(line_conn(a_prod["bottom"][0], a_prod["bottom"][1], a_cat["top"][0], a_cat["top"][1], label="in", m1="0..*", m2="1"))
    s1.append(line_conn(a_cust["bottom"][0], a_cust["bottom"][1], a_cart["top"][0], a_cart["top"][1], label="owns", m1="1", m2="1", marker_start="diamond-comp"))
    s1.append(line_conn(a_cart["right"][0], a_cart["right"][1], a_citem["left"][0], a_citem["left"][1], label="contains", m1="1", m2="0..*", marker_start="diamond-comp"))
    s1.append(line_conn(a_citem["right"][0], a_citem["right"][1], a_prod["left"][0], 610, label="refers to", m1="*", m2="1"))
    render_svg_to_png("\n".join(s1), w1, h1, out1, title="Updated Class Diagram 1: Users, Product Catalogue, Images & Shopping Cart")

    # CD2 Updated (adds TicketResponse, AuditLog, Report)
    out2 = os.path.join(BASE, "02_Updated_Phase1_Diagrams", "Class_Diagram_Updated", "CD2_Updated_Orders_Payment_Delivery_Support.png")
    w2, h2 = 1660, 1020
    s2 = []
    b_slot, a_slot = uml_class_box(40, 30, 240, "DeliveryTimeSlot", ["- slotId: int", "- slotDate: Date", "- startTime / endTime: Time", "- maxOrders / currentOrders: int"], ["+ isAvailable(): boolean"])
    b_promo, a_promo = uml_class_box(330, 30, 260, "Promotion", ["- promoId: int", "- code: String", "- discountType / Value: Str/Dec", "- minOrderAmount: double", "- startDate / endDate: Date"], ["+ isValid(): boolean", "+ applyDiscount(amt): double"])
    b_rep, a_rep = uml_class_box(640, 30, 250, "Report", ["- reportType: String", "- title: String", "- columns: List<String>", "- rows: List<List>", "- summary: Dict"], ["+ generate(): Dict", "+ toCsv(): String"], header_fill="#fef3c7")
    b_audit, a_audit = uml_class_box(950, 30, 260, "AuditLog", ["- logId: int", "- userId: int", "- action: String", "- entityName / entityId: Str/Int", "- ipAddress / details: String"], ["+ record(): void"], header_fill="#fef3c7")
    b_notif, a_notif = uml_class_box(1280, 30, 290, "Notification", ["- notificationId: int", "- channel / type: String", "- title / message: String", "- isRead: boolean"], ["+ send(): void"])

    b_ord, a_ord = uml_class_box(420, 320, 290, "Order", ["- orderId: int", "- orderNumber: String", "- status / paymentStatus: String", "- subtotal / taxAmount: double", "- deliveryFee / discount: double", "- totalAmount: double", "- placedAt: DateTime"], ["+ confirm(): void", "+ cancel(reason: String): void", "+ canCancel(): boolean", "+ generateInvoice(): Invoice"])
    b_oitem, a_oitem = uml_class_box(40, 360, 260, "OrderItem", ["- orderItemId: int", "- productNameSnapshot: Str", "- unitPrice / quantity: Dec/Int", "- lineTotal: double"], ["+ getLineTotal(): double"])
    b_inv, a_inv = uml_class_box(800, 330, 250, "Invoice", ["- invoiceId: int", "- invoiceNumber: String", "- subtotal / tax / total: double", "- issuedAt: DateTime"], ["+ generate(): void"])
    b_del, a_del = uml_class_box(1130, 330, 260, "Delivery", ["- deliveryId: int", "- status: String", "- currentLat / currentLng: double", "- estimatedArrivalTime: DateTime"], ["+ assign(agent): void", "+ updateStatus(s): void"])

    b_pay, a_pay = uml_class_box(420, 670, 280, "Payment", ["- paymentId: int", "- method / status: String", "- amount: double", "- gatewayTransactionId: String"], ["+ process(): boolean", "+ markSuccess(): void"])
    b_ref, a_ref = uml_class_box(40, 690, 260, "Refund", ["- refundId: int", "- amount / reason: Dec/Str", "- status: String", "- gatewayRefundId: String"], ["+ process(): boolean"])
    b_tkt, a_tkt = uml_class_box(800, 660, 270, "SupportTicket", ["- ticketId / ticketNumber: Int/Str", "- ticketType / issueCategory: Str", "- subject / status: String", "- priority: String"], ["+ create(): void", "+ updateStatus(s): void"])
    b_tresp, a_tresp = uml_class_box(1150, 680, 270, "TicketResponse", ["- responseId: int", "- responderId: int", "- responseText: String", "- isInternalNote: boolean"], ["+ post(): void"], header_fill="#fef3c7")

    b_pgw, _ = uml_class_box(1440, 660, 195, "PaymentGateway", [], ["+ charge(amt): Result", "+ refund(txId): Result"], stereotype="«interface»", header_fill="#f3e8ff")

    s2.extend([b_slot, b_promo, b_rep, b_audit, b_notif, b_ord, b_oitem, b_inv, b_del, b_pay, b_ref, b_tkt, b_tresp, b_pgw])
    s2.append(line_conn(a_slot["bottom"][0], a_slot["bottom"][1], a_ord["top"][0] - 40, a_ord["top"][1], label="schedules", m1="1", m2="0..*"))
    s2.append(line_conn(a_promo["bottom"][0], a_promo["bottom"][1], a_ord["top"][0] + 40, a_ord["top"][1], label="applies", m1="0..1", m2="0..*"))
    s2.append(line_conn(a_ord["left"][0], a_ord["left"][1], a_oitem["right"][0], a_oitem["right"][1], label="contains", m1="1", m2="1..*", marker_start="diamond-comp"))
    s2.append(line_conn(a_ord["right"][0], 410, a_inv["left"][0], 410, label="billed by", m1="1", m2="0..1"))
    s2.append(ortho_conn([(a_ord["right"][0], 490), (760, 490), (760, 560), (1100, 560), (1100, 420), a_del["left"]], label="delivered via"))
    s2.append(line_conn(a_ord["bottom"][0], a_ord["bottom"][1], a_pay["top"][0], a_pay["top"][1], label="paid by", m1="1", m2="1"))
    s2.append(line_conn(a_pay["left"][0], a_pay["left"][1], a_ref["right"][0], a_ref["right"][1], label="refunded by", m1="1", m2="0..*"))
    s2.append(ortho_conn([(a_ord["right"][0], 530), (745, 530), (745, 760), a_tkt["left"]], label="about (0..1)"))
    s2.append(line_conn(a_tkt["right"][0], a_tkt["right"][1], a_tresp["left"][0], a_tresp["left"][1], label="has", m1="1", m2="0..*", marker_start="diamond-comp"))
    s2.append(ortho_conn([a_pay["bottom"], (560, 940), (1535, 940), (1535, 795)], label="«uses»", dashed=True, marker_end="arrow-open"))
    render_svg_to_png("\n".join(s2), w2, h2, out2, title="Updated Class Diagram 2: Orders, Payments, Invoices, Delivery, Support & Audit Trail")


# ------------------------------------------------------------------
# 4. SYSTEM SEQUENCE DIAGRAMS (SSDs 1-4) & SEQUENCE DIAGRAMS (SD 1-6)
# ------------------------------------------------------------------
def gen_ssds_and_sds():
    seq_dir = os.path.join(BASE, "03_Sequence_and_SSD_Diagrams")

    # SSD1: Register, OTP Verify & Login
    draw_sequence_diagram(
        [("actor:User", "Visitor / User"), ("sys", ":FreshCartSystem")],
        [
            {"type": "msg", "from": "actor:User", "to": "sys", "label": "1: registerUser(name, email, phone, pwd, consent)"},
            {"type": "msg", "from": "sys", "to": "actor:User", "label": "1.1: return OTP Verification Prompt", "ret": True},
            {"type": "msg", "from": "actor:User", "to": "sys", "label": "2: verifyOTP(email, otpCode)"},
            {"type": "msg", "from": "sys", "to": "actor:User", "label": "2.1: accountVerified(status='Active')", "ret": True},
            {"type": "msg", "from": "actor:User", "to": "sys", "label": "3: login(emailOrPhone, password)"},
            {"type": "fragment_start", "kind": "alt", "guard": "[valid credentials & not locked]", "from_idx": 0, "to_idx": 1},
            {"type": "msg", "from": "sys", "to": "actor:User", "label": "3.1: startSession(role, dashboardRedirect)", "ret": True},
            {"type": "fragment_else", "guard": "[5 consecutive failed attempts]"},
            {"type": "msg", "from": "sys", "to": "actor:User", "label": "3.2: accountLockedError(15 min lockout)", "ret": True},
            {"type": "fragment_end"},
        ],
        os.path.join(seq_dir, "SSD1_Register_Login_Verify.png"),
        "System Sequence Diagram 1 (SSD): Account Registration, OTP Verification & Login",
        width=920,
    )

    # SSD2: Browse, Cart & Checkout
    draw_sequence_diagram(
        [("actor:Cust", "Customer"), ("sys", ":FreshCartSystem")],
        [
            {"type": "msg", "from": "actor:Cust", "to": "sys", "label": "1: searchProducts(query, categoryId, sortBy)"},
            {"type": "msg", "from": "sys", "to": "actor:Cust", "label": "1.1: productCatalogueList", "ret": True},
            {"type": "msg", "from": "actor:Cust", "to": "sys", "label": "2: addToCart(productId, quantity)"},
            {"type": "msg", "from": "sys", "to": "actor:Cust", "label": "2.1: updatedCartSummary(subtotal, vat, fee, total)", "ret": True},
            {"type": "msg", "from": "actor:Cust", "to": "sys", "label": "3: validatePromoCode(code)"},
            {"type": "msg", "from": "sys", "to": "actor:Cust", "label": "3.1: discountApplied(amount)", "ret": True},
            {"type": "msg", "from": "actor:Cust", "to": "sys", "label": "4: placeOrder(addressId, slotId, paymentMethod)"},
            {"type": "msg", "from": "sys", "to": "actor:Cust", "label": "4.1: orderConfirmed(orderNumber, invoiceNumber)", "ret": True},
        ],
        os.path.join(seq_dir, "SSD2_Browse_Cart_Checkout.png"),
        "System Sequence Diagram 2 (SSD): Browse Products, Cart Management & Checkout",
        width=920,
    )

    # SSD3: Order Fulfilment & Delivery
    draw_sequence_diagram(
        [("actor:Vend", "Vendor"), ("actor:Adm", "Administrator"), ("actor:Agent", "Delivery Agent"), ("sys", ":FreshCartSystem")],
        [
            {"type": "msg", "from": "actor:Vend", "to": "sys", "label": "1: acceptOrder(orderId)"},
            {"type": "msg", "from": "sys", "to": "actor:Vend", "label": "1.1: status='Preparing'", "ret": True},
            {"type": "msg", "from": "actor:Vend", "to": "sys", "label": "2: markReadyForPickup(orderId)"},
            {"type": "msg", "from": "sys", "to": "actor:Vend", "label": "2.1: status='ReadyForPickup'", "ret": True},
            {"type": "msg", "from": "actor:Adm", "to": "sys", "label": "3: assignDelivery(orderId, agentId)"},
            {"type": "msg", "from": "sys", "to": "actor:Adm", "label": "3.1: deliveryAssigned()", "ret": True},
            {"type": "msg", "from": "actor:Agent", "to": "sys", "label": "4: updateDeliveryStatus(deliveryId, 'OutForDelivery', lat, lng)"},
            {"type": "msg", "from": "sys", "to": "actor:Agent", "label": "4.1: liveTrackingAndETAUpdated", "ret": True},
            {"type": "msg", "from": "actor:Agent", "to": "sys", "label": "5: updateDeliveryStatus(deliveryId, 'Delivered')"},
            {"type": "msg", "from": "sys", "to": "actor:Agent", "label": "5.1: orderDelivered & COD settled", "ret": True},
        ],
        os.path.join(seq_dir, "SSD3_Order_Fulfilment_Delivery.png"),
        "System Sequence Diagram 3 (SSD): End-to-End Order Fulfilment & Delivery",
        width=1160,
    )

    # SSD4: Cancel Order, Refund & Support Ticket
    draw_sequence_diagram(
        [("actor:Cust", "Customer"), ("sys", ":FreshCartSystem"), ("actor:Adm", "Administrator")],
        [
            {"type": "msg", "from": "actor:Cust", "to": "sys", "label": "1: cancelOrder(orderId, reason)"},
            {"type": "fragment_start", "kind": "alt", "guard": "[status before OutForDelivery]", "from_idx": 0, "to_idx": 1},
            {"type": "msg", "from": "sys", "to": "actor:Cust", "label": "1.1: orderCancelled & refundIssued", "ret": True},
            {"type": "fragment_else", "guard": "[already dispatched]"},
            {"type": "msg", "from": "sys", "to": "actor:Cust", "label": "1.2: rejectCancel_PromptSupport()", "ret": True},
            {"type": "fragment_end"},
            {"type": "msg", "from": "actor:Cust", "to": "sys", "label": "2: submitTicket(orderId, category, subject, desc)"},
            {"type": "msg", "from": "sys", "to": "actor:Cust", "label": "2.1: ticketCreated(ticketNumber)", "ret": True},
            {"type": "msg", "from": "actor:Adm", "to": "sys", "label": "3: respondToTicket(ticketId, responseText, 'Resolved')"},
            {"type": "msg", "from": "sys", "to": "actor:Adm", "label": "3.1: customerNotified", "ret": True},
        ],
        os.path.join(seq_dir, "SSD4_Cancel_Order_Refund_Support.png"),
        "System Sequence Diagram 4 (SSD): Order Cancellation, Refund & Customer Support",
        width=1020,
    )

    # SD1: User Authentication & 5-Attempt Lockout (Object Level)
    draw_sequence_diagram(
        [("actor:U", "User"), ("ctrl", "authCtrl : AuthController"), ("svc", "authSvc : AuthService"), ("db", "dbMgr : DatabaseManager"), ("obs", "auditObs : AuditLogObserver")],
        [
            {"type": "msg", "from": "actor:U", "to": "ctrl", "label": "1: POST /login (identifier, password)"},
            {"type": "msg", "from": "ctrl", "to": "svc", "label": "1.1: login(identifier, password)"},
            {"type": "msg", "from": "svc", "to": "db", "label": "1.1.1: SELECT * FROM users WHERE email=?"},
            {"type": "msg", "from": "db", "to": "svc", "label": "userRecord", "ret": True},
            {"type": "msg", "from": "svc", "to": "svc", "label": "1.1.2: bcrypt.checkpw(pwd, hash)"},
            {"type": "fragment_start", "kind": "alt", "guard": "[password valid & not locked]", "from_idx": 1, "to_idx": 4},
            {"type": "msg", "from": "svc", "to": "db", "label": "1.1.3: UPDATE users SET failed_attempts=0"},
            {"type": "msg", "from": "svc", "to": "obs", "label": "1.1.4: notify('USER_LOGIN', payload)"},
            {"type": "msg", "from": "svc", "to": "ctrl", "label": "(True, userDict)", "ret": True},
            {"type": "fragment_else", "guard": "[failed_attempts + 1 >= 5]"},
            {"type": "msg", "from": "svc", "to": "db", "label": "1.1.5: UPDATE users SET locked_until=now+15m"},
            {"type": "msg", "from": "svc", "to": "obs", "label": "1.1.6: notify('ACCOUNT_LOCKED', payload)"},
            {"type": "msg", "from": "svc", "to": "ctrl", "label": "(False, 'Account temporarily locked')", "ret": True},
            {"type": "fragment_end"},
            {"type": "msg", "from": "ctrl", "to": "actor:U", "label": "1.2: Render Dashboard or Lockout Alert", "ret": True},
        ],
        os.path.join(seq_dir, "SD1_User_Auth_and_Lockout.png"),
        "Sequence Diagram 1: User Authentication & 5-Attempt Account Lockout (MVC + Singleton + Observer)",
        width=1340,
    )

    # SD2: Checkout with Strategy, Factory & Observer Patterns
    draw_sequence_diagram(
        [("actor:C", "Customer"), ("ctrl", "chkCtrl : CheckoutController"), ("svc", "chkSvc : CheckoutService"), ("fac", ":PaymentProcessorFactory"), ("strat", "ps : PaymentStrategy"), ("db", "dbMgr : DatabaseManager"), ("evt", "events : EventManager")],
        [
            {"type": "msg", "from": "actor:C", "to": "ctrl", "label": "1: POST /checkout (addr, slot, method, promo)"},
            {"type": "msg", "from": "ctrl", "to": "svc", "label": "1.1: placeOrder(uid, addrId, slotId, method, promo)"},
            {"type": "msg", "from": "svc", "to": "svc", "label": "1.1.1: validatePromoCode(promo, subtotal)"},
            {"type": "msg", "from": "svc", "to": "fac", "label": "1.1.2: create(method)"},
            {"type": "msg", "from": "fac", "to": "svc", "label": "paymentStrategy", "ret": True},
            {"type": "msg", "from": "svc", "to": "strat", "label": "1.1.3: pay(totalAmount, metadata)"},
            {"type": "msg", "from": "strat", "to": "svc", "label": "PaymentResult(success=True, txId)", "ret": True},
            {"type": "fragment_start", "kind": "alt", "guard": "[payResult.success == True]", "from_idx": 2, "to_idx": 6},
            {"type": "msg", "from": "svc", "to": "db", "label": "1.1.4: INSERT order, items, payment, invoice; decrement stock"},
            {"type": "msg", "from": "db", "to": "svc", "label": "commitTransaction(orderId)", "ret": True},
            {"type": "msg", "from": "svc", "to": "evt", "label": "1.1.5: notify('ORDER_PLACED' & 'VENDOR_NEW_ORDER')"},
            {"type": "msg", "from": "svc", "to": "evt", "label": "1.1.6: notify('STOCK_UPDATED') [loop items]"},
            {"type": "fragment_end"},
            {"type": "msg", "from": "svc", "to": "ctrl", "label": "orderSummary", "ret": True},
            {"type": "msg", "from": "ctrl", "to": "actor:C", "label": "1.2: Redirect to Order Confirmation & E-Invoice", "ret": True},
        ],
        os.path.join(seq_dir, "SD2_Checkout_Payment_Strategy_Observer.png"),
        "Sequence Diagram 2: Checkout Flow with Factory Method, Payment Strategy & Observer Events",
        width=1460,
    )

    # SD3: Order Fulfilment & Live Delivery Tracking
    draw_sequence_diagram(
        [("actor:V", "Vendor"), ("actor:A", "Admin"), ("actor:D", "DeliveryAgent"), ("dSvc", "delSvc : DeliveryService"), ("db", "dbMgr : DatabaseManager"), ("evt", "events : EventManager")],
        [
            {"type": "msg", "from": "actor:V", "to": "db", "label": "1: Vendor marks Order 'ReadyForPickup'"},
            {"type": "msg", "from": "actor:A", "to": "db", "label": "2: assignDelivery(orderId, agentId)"},
            {"type": "msg", "from": "db", "to": "evt", "label": "2.1: notify('DELIVERY_ASSIGNED' -> Agent)", "async": True},
            {"type": "msg", "from": "actor:D", "to": "dSvc", "label": "3: updateDeliveryStatus(id, 'OutForDelivery', lat, lng)"},
            {"type": "msg", "from": "dSvc", "to": "db", "label": "3.1: UPDATE deliveries & orders SET status='OutForDelivery'"},
            {"type": "msg", "from": "dSvc", "to": "evt", "label": "3.2: notify('DELIVERY_UPDATED' -> Customer)"},
            {"type": "msg", "from": "actor:D", "to": "dSvc", "label": "4: updateDeliveryStatus(id, 'Delivered')"},
            {"type": "msg", "from": "dSvc", "to": "db", "label": "4.1: UPDATE orders='Delivered', settle COD='Paid'"},
            {"type": "msg", "from": "dSvc", "to": "evt", "label": "4.2: notify('DELIVERY_UPDATED' -> Customer)"},
            {"type": "msg", "from": "dSvc", "to": "actor:D", "label": "4.3: Delivery Completed Confirmation", "ret": True},
        ],
        os.path.join(seq_dir, "SD3_Order_Fulfilment_and_Delivery_Tracking.png"),
        "Sequence Diagram 3: Order Fulfilment, Admin Dispatch & Courier GPS Delivery Tracking",
        width=1360,
    )

    # SD4: Cancel Order & Automated Refund
    draw_sequence_diagram(
        [("actor:C", "Customer"), ("ctrl", "ordCtrl : OrdersController"), ("svc", "ordSvc : OrderService"), ("fac", ":PaymentProcessorFactory"), ("db", "dbMgr : DatabaseManager"), ("evt", "events : EventManager")],
        [
            {"type": "msg", "from": "actor:C", "to": "ctrl", "label": "1: POST /orders/{id}/cancel (reason)"},
            {"type": "msg", "from": "ctrl", "to": "svc", "label": "1.1: cancelOrder(orderId, customerId, reason)"},
            {"type": "msg", "from": "svc", "to": "db", "label": "1.1.1: SELECT status, payment_status FROM orders"},
            {"type": "db" if False else "msg", "from": "db", "to": "svc", "label": "orderRow", "ret": True},
            {"type": "fragment_start", "kind": "alt", "guard": "[status in ('Confirmed','Preparing','ReadyForPickup')]", "from_idx": 1, "to_idx": 5},
            {"type": "msg", "from": "svc", "to": "db", "label": "1.1.2: Restore product stock_quantity"},
            {"type": "msg", "from": "svc", "to": "fac", "label": "1.1.3: create(method).refund(txId, amount) [if Paid]"},
            {"type": "msg", "from": "fac", "to": "svc", "label": "RefundResult(Completed, refId)", "ret": True},
            {"type": "msg", "from": "svc", "to": "db", "label": "1.1.4: UPDATE order='Cancelled', INSERT refund"},
            {"type": "msg", "from": "svc", "to": "evt", "label": "1.1.5: notify('REFUND_PROCESSED' -> Customer)"},
            {"type": "fragment_else", "guard": "[status == 'OutForDelivery' or 'Delivered']"},
            {"type": "msg", "from": "svc", "to": "ctrl", "label": "(False, 'Already dispatched; contact support')", "ret": True},
            {"type": "fragment_end"},
            {"type": "msg", "from": "ctrl", "to": "actor:C", "label": "1.2: Redirect to Order Detail with Flash Status", "ret": True},
        ],
        os.path.join(seq_dir, "SD4_Cancel_Order_and_Refund.png"),
        "Sequence Diagram 4: Order Cancellation, Inventory Restoration & Automated Gateway Refund",
        width=1380,
    )

    # SD5: Vendor Stock Update & InventoryAlertObserver
    draw_sequence_diagram(
        [("actor:V", "Vendor"), ("vCtrl", "vendorCtrl : VendorController"), ("vSvc", "vendorSvc : VendorService"), ("db", "dbMgr : DatabaseManager"), ("evt", "events : EventManager"), ("invObs", "stockObs : InventoryAlertObserver")],
        [
            {"type": "msg", "from": "actor:V", "to": "vCtrl", "label": "1: POST /vendor/products/{id}/stock (qty)"},
            {"type": "msg", "from": "vCtrl", "to": "vSvc", "label": "1.1: updateStock(vendorId, productId, qty)"},
            {"type": "msg", "from": "vSvc", "to": "db", "label": "1.1.1: UPDATE products SET stock_quantity=?, is_out_of_stock=(qty==0)"},
            {"type": "msg", "from": "vSvc", "to": "evt", "label": "1.1.2: notify('STOCK_UPDATED', payload)"},
            {"type": "msg", "from": "evt", "to": "invObs", "label": "1.1.2.1: update('STOCK_UPDATED', payload)"},
            {"type": "fragment_start", "kind": "alt", "guard": "[qty == 0]", "from_idx": 3, "to_idx": 5},
            {"type": "msg", "from": "invObs", "to": "db", "label": "INSERT notification ('OUT_OF_STOCK_ALERT')"},
            {"type": "fragment_else", "guard": "[0 < qty <= low_stock_threshold]"},
            {"type": "msg", "from": "invObs", "to": "db", "label": "INSERT notification ('LOW_STOCK_ALERT')"},
            {"type": "fragment_end"},
            {"type": "msg", "from": "vSvc", "to": "vCtrl", "label": "(True, statusMessage)", "ret": True},
            {"type": "msg", "from": "vCtrl", "to": "actor:V", "label": "1.2: Refresh Vendor Dashboard Alerts", "ret": True},
        ],
        os.path.join(seq_dir, "SD5_Vendor_Stock_and_LowStock_Observer.png"),
        "Sequence Diagram 5: Vendor Stock Management & Automatic Out-of-Stock / Low-Stock Observer",
        width=1360,
    )

    # SD6: Admin Reports (Factory Method) & Support Ticket Resolution
    draw_sequence_diagram(
        [("actor:A", "Administrator"), ("ctrl", "admCtrl : AdminController"), ("svc", "admSvc : AdminSupportService"), ("rfac", ":ReportGeneratorFactory"), ("rgen", "rep : ReportGenerator"), ("db", "dbMgr : DatabaseManager")],
        [
            {"type": "msg", "from": "actor:A", "to": "ctrl", "label": "1: GET /admin?report=sales"},
            {"type": "msg", "from": "ctrl", "to": "svc", "label": "1.1: generateReport('sales')"},
            {"type": "msg", "from": "svc", "to": "rfac", "label": "1.1.1: create('sales')"},
            {"type": "msg", "from": "rfac", "to": "svc", "label": "SalesReportGenerator", "ret": True},
            {"type": "msg", "from": "svc", "to": "rgen", "label": "1.1.2: generate(conn)"},
            {"type": "msg", "from": "rgen", "to": "db", "label": "1.1.2.1: Execute aggregated SQL query"},
            {"type": "msg", "from": "db", "to": "rgen", "label": "resultRows", "ret": True},
            {"type": "msg", "from": "rgen", "to": "svc", "label": "reportDict (columns, rows, summary)", "ret": True},
            {"type": "msg", "from": "ctrl", "to": "actor:A", "label": "1.2: Render Admin Report + CSV Export", "ret": True},
            {"type": "msg", "from": "actor:A", "to": "ctrl", "label": "2: POST /admin/tickets/{id}/respond (text, 'Resolved')"},
            {"type": "msg", "from": "ctrl", "to": "svc", "label": "2.1: respondToTicket(adminId, ticketId, text, 'Resolved')"},
            {"type": "msg", "from": "svc", "to": "db", "label": "2.1.1: INSERT ticket_responses & UPDATE support_tickets"},
            {"type": "msg", "from": "ctrl", "to": "actor:A", "label": "2.2: Flash Confirmation", "ret": True},
        ],
        os.path.join(seq_dir, "SD6_Admin_Reports_and_Support_Ticket.png"),
        "Sequence Diagram 6: Admin Report Generation (Factory Method) & Support Ticket Resolution",
        width=1360,
    )


if __name__ == "__main__":
    gen_ad12()
    gen_erd_v2()
    gen_updated_class_diagrams()
    gen_ssds_and_sds()
    print("PART1_DIAGRAMS_DONE")
