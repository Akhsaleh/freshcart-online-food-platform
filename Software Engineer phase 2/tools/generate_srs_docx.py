"""Generate Official IEEE Std 830-1998 Software Requirements Specification v2.0 (.docx & .md)
strictly following Project/SRS_template-ieee.docx and synchronized with the implemented FreshCart MVC system."""

from __future__ import annotations

import os
from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Inches, Pt, RGBColor
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

BASE = r"c:\Users\PC\Desktop\ECU\Software Engineering_\Project\Software Engineer phase 2"
OUT_DOCX = os.path.join(BASE, "01_SRS_and_Jira", "Software_Requirements_Specification_IEEE_v2.docx")
OUT_MD = os.path.join(BASE, "01_SRS_and_Jira", "Software_Requirements_Specification_IEEE_v2.md")


def shade_cell(cell, hex_color: str) -> None:
    shading = OxmlElement("w:shd")
    shading.set(qn("w:fill"), hex_color)
    cell._tc.get_or_add_tcPr().append(shading)


def add_styled_table(doc: Document, headers: list[str], rows: list[list[str]], col_widths=None) -> None:
    tbl = doc.add_table(rows=1 + len(rows), cols=len(headers))
    tbl.style = "Table Grid"
    hdr = tbl.rows[0].cells
    for i, h in enumerate(headers):
        hdr[i].text = ""
        p = hdr[i].paragraphs[0]
        r = p.add_run(h)
        r.bold = True
        r.font.size = Pt(9.5)
        r.font.color.rgb = RGBColor(255, 255, 255)
        shade_cell(hdr[i], "0F766E")
        if col_widths and i < len(col_widths):
            hdr[i].width = Inches(col_widths[i])
    for r_idx, row in enumerate(rows):
        cells = tbl.rows[r_idx + 1].cells
        bg = "F8FAFC" if r_idx % 2 == 1 else "FFFFFF"
        for c_idx, val in enumerate(row):
            cells[c_idx].text = ""
            p = cells[c_idx].paragraphs[0]
            run = p.add_run(str(val))
            run.font.size = Pt(9)
            shade_cell(cells[c_idx], bg)
            if col_widths and c_idx < len(col_widths):
                cells[c_idx].width = Inches(col_widths[c_idx])
    doc.add_paragraph("")


def build_srs() -> None:
    doc = Document()
    style = doc.styles["Normal"]
    style.font.name = "Calibri"
    style.font.size = Pt(10.5)

    # Cover Page (matches SRS_template-ieee.docx)
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(60)
    r = p.add_run("Software Requirements Specification\nfor\nFreshCart — Online Food Shopping Platform")
    r.bold = True
    r.font.size = Pt(24)
    r.font.color.rgb = RGBColor(15, 118, 110)

    sub = doc.add_paragraph()
    sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
    sub.paragraph_format.space_before = Pt(16)
    sub.add_run("Version 2.0 (Phase 2 Final — Synchronized with Implemented MVC System)\n\n"
                "Prepared for: Software Engineering I — Egyptian Chinese University (ECU)\n"
                "Standard: IEEE Std 830-1998 (Official Course SRS Template)\n"
                "Date: December 2026\n"
                "Agile Tracking: Jira Project Key FC (4 Sprints, 8 Epics, 22 User Stories)")

    doc.add_page_break()

    # Table of Contents Summary & Revision History
    doc.add_heading("Table of Contents", level=1)
    toc_items = [
        "Revision History",
        "1. Introduction (1.1 Purpose, 1.2 Document Conventions, 1.3 Intended Audience, 1.4 Product Scope, 1.5 References)",
        "2. Overall Description (2.1 Product Perspective, 2.2 Product Functions, 2.3 User Classes, 2.4 Operating Environment, 2.5 Constraints, 2.6 User Documentation, 2.7 Assumptions & Dependencies)",
        "3. External Interface Requirements (3.1 User Interfaces, 3.2 Hardware, 3.3 Software, 3.4 Communications)",
        "4. System Features (4.1 Account & Auth, 4.2 Catalogue & Reviews, 4.3 Shopping Cart, 4.4 Checkout & Payments, 4.5 Orders & Refunds, 4.6 Vendor Hub, 4.7 Delivery Logistics, 4.8 Admin & Support)",
        "5. Other Nonfunctional Requirements (5.1 Performance, 5.2 Safety, 5.3 Security, 5.4 Quality Attributes, 5.5 Business Rules)",
        "6. Other Requirements (Legal — Egypt Law 151/2020, Bilingual EN/AR RTL)",
        "Appendix A: Glossary | Appendix B: Analysis & Design Models | Appendix C: To Be Determined List",
    ]
    for item in toc_items:
        doc.add_paragraph(item, style="List Bullet")

    doc.add_heading("Revision History", level=1)
    add_styled_table(
        doc,
        ["Name", "Date", "Reason For Changes", "Version"],
        [
            ["Project Team", "Nov 2026", "Initial Phase 1 SRS baseline (FR-1..41, NFR-1..30).", "1.0"],
            ["Project Team", "Dec 2026", "Phase 2 Full IEEE Template alignment: added Document Conventions, Operating Environment, User Documentation, Stimulus/Response per feature, Safety/Business Rules, Jira traceability (FC), 24-table ERD v2, MVC & 4 Design Patterns sync, resolved all Phase 1 TBDs.", "2.0"],
        ],
        [1.3, 1.0, 3.5, 0.7],
    )

    # Section 1
    doc.add_heading("1. Introduction", level=1)
    doc.add_heading("1.1 Purpose", level=2)
    doc.add_paragraph(
        "This Software Requirements Specification (SRS v2.0) defines the complete functional and non-functional requirements for the "
        "FreshCart Online Food Shopping Platform (Release 2.0). It resolves all template omissions from Phase 1 and matches the delivered "
        "Python/Flask Model-View-Controller (MVC) web application, 24-table 3NF relational database, Jira backlog, and 36-case verification suite."
    )
    doc.add_heading("1.2 Document Conventions", level=2)
    doc.add_paragraph(
        "Requirements follow IEEE 830 identifiers: FR-1 through FR-41 (Functional Requirements) and NFR-1 through NFR-30 (Non-Functional Requirements). "
        "Priority levels (High, Medium, Low) inherit to child stimulus/response flows unless explicitly overridden. Monetary values are stated in Egyptian Pounds (EGP)."
    )
    doc.add_heading("1.3 Intended Audience and Reading Suggestions", level=2)
    doc.add_paragraph(
        "Intended for Software Engineering I instructors/TAs (grading Phase 2 traceability), backend/frontend developers (referencing MVC Blueprints & Patterns), "
        "QA testers (deriving EP/BVA/Use-Case tests in Section 4 & Test Plan), and product managers (tracking Jira Epics/Stories). Readers should review Sections 1–2 for context, "
        "Section 4 for feature contracts, and Section 5 + Appendix B for quality and UML architecture."
    )
    doc.add_heading("1.4 Product Scope", level=2)
    doc.add_paragraph(
        "FreshCart enables Customers to discover bilingual (English/Arabic RTL) grocery and food items across multiple local Vendors, inspect nutrition/allergen labels, "
        "manage persistent carts, check out using promo codes and multiple payment methods (Credit/Debit Card, Digital Wallet, Cash on Delivery), receive electronic tax invoices, "
        "track courier deliveries in real time, and submit support tickets. Vendors manage inventory with automated Out-of-Stock/Low-Stock alerts; Delivery Agents update status and GPS/ETA; "
        "Administrators govern users, categories, promotions, dispatch assignments, and analytical reports. Physical warehouse storage and food manufacturing remain out of scope."
    )
    doc.add_heading("1.5 References", level=2)
    for ref in [
        "IEEE Std 830-1998, Recommended Practice for Software Requirements Specifications",
        "Official ECU Course SRS Template (Project/SRS_template-ieee.docx)",
        "Egypt Personal Data Protection Law No. 151 of 2020",
        "PCI DSS v4.0 (Tokenized Payment Gateway Handling) & WCAG 2.1 Level AA",
        "Phase 2 Jira Backlog (01_SRS_and_Jira/Jira_Backlog_Import.csv) & Master Report",
    ]:
        doc.add_paragraph(ref, style="List Bullet")

    # Section 2
    doc.add_heading("2. Overall Description", level=1)
    doc.add_heading("2.1 Product Perspective", level=2)
    doc.add_paragraph(
        "FreshCart is a self-contained 4-tier Client-Server and MVC web platform built on Python 3.14 + Flask Blueprints, SQLite 3 / PostgreSQL 14+ (24 3NF tables), "
        "and responsive Bootstrap 5.3 LTR/RTL views, integrating via clean strategy/observer interfaces with simulated Payment Gateway, SMS/Email/Push Notification, and Map/GPS services."
    )
    doc.add_heading("2.2 Product Functions", level=2)
    for fn in [
        "Account Registration with Law 151 consent, 6-digit OTP verification, RBAC login, 5-attempt lockout, 30-min idle timeout, password reset, and bilingual profiles (FR-1..5)",
        "Bilingual EN/AR product catalogue browsing, search, multi-attribute filtering/sorting, food safety info, and verified reviews (FR-6..10)",
        "Cross-session database-persisted shopping cart with automatic subtotal, 14% VAT, and free/flat delivery calculation (FR-11..14)",
        "Checkout with saved/new addresses, capacity-checked delivery slots, Strategy promo discounts, tokenized payments, and printable tax invoices (FR-15..23)",
        "Real-time 5-stage order tracking, courier ETA, 1-click reorder, pre-dispatch cancellation, and automated refunds (FR-24..28, FR-31)",
        "Vendor Hub for product CRUD, automatic Out-of-Stock flag at qty=0, Observer low-stock alerts, and order acceptance/rejection (FR-32..35)",
        "Delivery Agent portal for availability toggle, status/GPS updates, and automatic COD cash settlement (FR-29..31)",
        "Admin Console for user lifecycle, categories/vendors, dispatch assignment, promos, Factory Method reports (Sales/Orders/Revenue/Users + CSV), and Support tickets (FR-36..41)",
    ]:
        doc.add_paragraph(fn, style="List Bullet")

    doc.add_heading("2.3 User Classes and Characteristics", level=2)
    add_styled_table(
        doc,
        ["User Class", "RBAC Role", "Primary Responsibilities", "Technical Profile"],
        [
            ["Customer", "Customer", "Browse, cart, checkout, track orders, review, cancel, open tickets", "General web/mobile shopper (EN or AR RTL)"],
            ["Vendor / Merchant", "Vendor", "Manage store products, stock levels, accept/ready/reject orders", "Store manager using Vendor Hub"],
            ["Delivery Agent", "DeliveryAgent", "Toggle availability, pick up & deliver orders, stream GPS/ETA, collect COD", "Mobile courier using responsive portal"],
            ["Administrator", "Administrator", "Manage users/categories/vendors/promos, dispatch orders, export reports, resolve tickets", "Operations & platform support staff"],
        ],
        [1.2, 1.1, 2.7, 1.5],
    )

    doc.add_heading("2.4 Operating Environment", level=2)
    doc.add_paragraph(
        "Server: Python 3.10+ (verified on Python 3.14.10), Flask 3.1.3, bcrypt 5.1.0, SQLite 3 (dev/demo) or PostgreSQL 14+ (production DDL provided). "
        "Client: Latest Chrome, Edge, Firefox, Safari on Desktop (1440x900+), Tablet, and Mobile (390x844+). All Bootstrap 5.3 CSS/RTL/JS and Icons are bundled locally for offline resilience."
    )
    doc.add_heading("2.5 Design and Implementation Constraints", level=2)
    doc.add_paragraph(
        "1) Strict 4-Tier MVC separation (Controllers -> Services -> Patterns/Models -> DatabaseManager Singleton). "
        "2) Zero card PAN/CVV persistence (PCI-DSS NFR-7). 3) All passwords salted with bcrypt (NFR-6). "
        "4) Bilingual LTR/RTL UI (`bootstrap.min.css` & `bootstrap.rtl.min.css`). 5) All 24 relational tables normalized to 3NF."
    )
    doc.add_heading("2.6 User Documentation", level=2)
    doc.add_paragraph(
        "Delivered alongside the software: README.md quickstart with demo role credentials, Discussion_and_Presentation_Guide.md, "
        "Frontend_UI_UX_and_Responsive_Guide.md, Jira_Project_Plan_and_Board.md, and Manual_Test_Execution_Demo.mp4 video walkthrough."
    )
    doc.add_heading("2.7 Assumptions and Dependencies", level=2)
    doc.add_paragraph(
        "Users operate modern HTML5 browsers with JavaScript enabled; external Payment, SMS/Email, and Map APIs are abstracted behind Python Strategy/Observer adapters ready for production credentials."
    )

    # Section 3
    doc.add_heading("3. External Interface Requirements", level=1)
    doc.add_heading("3.1 User Interfaces", level=2)
    doc.add_paragraph("Bootstrap 5.3 responsive templates supporting LTR English and RTL Arabic (`dir='rtl'`), accessible contrast, sticky mobile bottom navigation (`d-md-none`), and printable e-invoices.")
    doc.add_heading("3.2 Hardware Interfaces", level=2)
    doc.add_paragraph("Standard desktop/laptop/tablet/smartphone devices; courier devices supply latitude/longitude GPS coordinates to the Delivery Portal.")
    doc.add_heading("3.3 Software Interfaces", level=2)
    doc.add_paragraph("SQLite 3 / PostgreSQL 14+ RDBMS (`schema_sqlite.sql` & `schema_postgres.sql`); `PaymentStrategy` gateway interface; `EventManager` notification bus; `ReportGenerator` CSV exporter.")
    doc.add_heading("3.4 Communications Interfaces", level=2)
    doc.add_paragraph("HTTP/HTTPS RESTful form & JSON endpoints (`/api/validate-promo`) protected by CSRF tokens and session cookies (`SameSite` / 30-min expiration).")

    # Section 4: System Features (All FR-1..FR-41 mapped cleanly with Priority, Stimulus/Response, Jira & Module)
    doc.add_heading("4. System Features", level=1)
    features = [
        ("4.1 Account & Authentication (Module 1 | Jira Epic 1)", "High", "FR-1..FR-5",
         "Stimulus: Visitor registers with consent or User logs in / requests OTP password reset. Response: System hashes password (bcrypt), validates 6-digit OTP, locks account for 15 min after 5 failures (NFR-9), enforces 30-min idle timeout (NFR-10), and manages profile/addresses.",
         "FR-1: Register with email/phone, pwd & Law 151 consent.\nFR-2: Verify OTP within 10 min.\nFR-3: Secure RBAC login/logout.\nFR-4: Password reset via OTP.\nFR-5: Profile, language (en/ar) & saved addresses."),
        ("4.2 Product Catalogue & Reviews (Module 2 | Jira Epic 2)", "High", "FR-6..FR-10",
         "Stimulus: User selects category, enters keyword, applies brand/price/rating/stock filters, or submits verified review. Response: Indexed SQL query returns sorted products; Product page shows nutrition/allergens/expiry (NFR-29) and recalculates avg_rating.",
         "FR-6: Category browsing.\nFR-7: EN/AR keyword search.\nFR-8: Multi-attribute filter & sort.\nFR-9: Nutrition, ingredients, allergens & expiry.\nFR-10: Verified-purchase 1–5 star ratings & reviews."),
        ("4.3 Persistent Shopping Cart (Module 3 | Jira Epic 3)", "High", "FR-11..FR-14",
         "Stimulus: Customer adds/updates/removes product in cart. Response: System checks stock availability, updates cart_items in DB across sessions, and computes subtotal, 14% VAT, and delivery fee (free >= 400 EGP).",
         "FR-11: Add to cart with stock check.\nFR-12: Update qty / remove item.\nFR-13: Auto-calculate subtotal, 14% VAT, delivery & total.\nFR-14: Persist cart in DB across sessions."),
        ("4.4 Checkout, Promotions & Payments (Module 4 | Jira Epic 4)", "Highest", "FR-15..FR-23",
         "Stimulus: Customer selects address, time slot, optional promo code, and payment method. Response: DiscountStrategy computes coupon discount; PaymentProcessorFactory executes selected PaymentStrategy; atomic DB transaction creates Order, Invoice & decrements stock.",
         "FR-15: Select or add address.\nFR-16: Capacity-checked time slot.\nFR-17: Promo code validation.\nFR-18: Order summary review.\nFR-19: Unique Order ID & confirmation.\nFR-20..22: Card/Wallet/COD tokenized processing & status alerts.\nFR-23: Electronic Tax Invoice."),
        ("4.5 Order Tracking, Reorder & Refunds (Module 5 | Jira Epic 5)", "High", "FR-24..FR-28, FR-31",
         "Stimulus: Customer opens order tracking, clicks Reorder, or requests cancellation. Response: Stepper displays status + courier ETA; Reorder copies available items to cart; Pre-dispatch cancel restores stock and issues gateway refund.",
         "FR-24: Auto refunds on cancelled/rejected online orders.\nFR-25: Real-time 5-step tracking.\nFR-26: Push/Email/SMS notifications.\nFR-27: Order history & 1-click reorder.\nFR-28: Cancel prior to OutForDelivery.\nFR-31: Courier name, phone & ETA."),
        ("4.6 Vendor Hub & Stock Alerts (Module 6 | Jira Epic 6)", "High", "FR-32..FR-35",
         "Stimulus: Vendor creates/edits products, updates stock, or accepts/readies/rejects orders. Response: qty=0 auto-marks Out of Stock; qty <= threshold fires InventoryAlertObserver low-stock notification; rejection auto-refunds paid orders.",
         "FR-32: Add/edit/archive products.\nFR-33: Accept, mark ReadyForPickup, or Reject orders.\nFR-34: Auto Out-of-Stock at qty=0.\nFR-35: Low-stock alerts to vendor."),
        ("4.7 Delivery Logistics & Courier Portal (Module 7 | Jira Epic 7)", "High", "FR-29..FR-31",
         "Stimulus: Admin assigns ready order; Courier toggles availability and updates delivery status/GPS. Response: Order/delivery transition to PickedUp -> OutForDelivery -> Delivered; COD payments auto-settle to Paid.",
         "FR-29: Admin assigns delivery agent.\nFR-30: Courier views queue & updates status/GPS.\nFR-31: Live ETA & coordinates."),
        ("4.8 Administration & Customer Support (Module 8 | Jira Epic 8)", "Highest", "FR-36..FR-41",
         "Stimulus: Admin governs accounts/categories/promos/reports or Customer opens support ticket. Response: ReportGeneratorFactory produces Sales/Orders/Revenue/User reports + CSV; Admin resolves tickets into ticket_responses.",
         "FR-36: View/Activate/Suspend/Delete users.\nFR-37: Manage categories & vendors.\nFR-38: Create/manage promo codes.\nFR-39: Sales/Order/Revenue/User reports.\nFR-40..41: Submit & resolve support/order-issue tickets."),
    ]
    for title, prio, frs, stim, reqs in features:
        doc.add_heading(title, level=2)
        doc.add_paragraph(f"Priority: {prio} | Covered Requirements: {frs}")
        doc.add_paragraph(stim)
        doc.add_paragraph(reqs)

    # Section 5
    doc.add_heading("5. Other Nonfunctional Requirements", level=1)
    add_styled_table(
        doc,
        ["Section & IDs", "Category", "Verified Implementation in Phase 2"],
        [
            ["5.1 (NFR-1..4)", "Performance", "B-Tree SQL indexes on product names, category, price, rating; lightweight SSR HTML + local Bootstrap assets (<1s local response)."],
            ["5.2 (NFR-29)", "Safety Requirements", "Explicit allergen_info, ingredients, nutrition_info, and expiry_date rendered prominently on product detail pages."],
            ["5.3 (NFR-5..11)", "Security Requirements", "bcrypt password hashes (cost 10), RBAC decorators, 5-attempt lockout, 30-min session expiration, CSRF tokens, parameterized SQL, Jinja2 XSS escaping, tokenized PCI-DSS payments."],
            ["5.4 (NFR-12..27)", "Quality Attributes", "ACID DB transactions (NFR-15), WCAG-accessible Bootstrap contrast (NFR-19), responsive mobile/desktop (NFR-21), modular 8-service MVC + 4 GoF/Lecture 9 patterns (NFR-25), AuditLogObserver (NFR-27)."],
            ["5.5", "Business Rules", "1) 14% VAT applied to post-discount subtotal. 2) Free delivery >= 400 EGP, else 25 EGP. 3) Pre-dispatch cancellation only. 4) Verified delivery required before product review. 5) 5 failed logins trigger 15-min lockout."],
        ],
        [1.2, 1.4, 3.9],
    )

    # Section 6 & Appendices
    doc.add_heading("6. Other Requirements", level=1)
    doc.add_paragraph(
        "Legal & Regulatory (NFR-28, NFR-30): Mandatory Egypt Personal Data Protection Law No. 151/2020 consent checkbox stored with timestamp in customers.consent_given_at, plus soft-delete support. "
        "Internationalization (NFR-17): Live English (LTR) and Arabic (RTL) toggling across navigation, categories, and product catalogue."
    )

    doc.add_heading("Appendix A: Glossary", level=1)
    doc.add_paragraph("SRS: Software Requirements Specification; FR/NFR: Functional/Non-Functional Requirement; MVC: Model-View-Controller; RBAC: Role-Based Access Control; COD: Cash on Delivery; OTP: One-Time Password; RTL: Right-to-Left; EGP: Egyptian Pound; PCI-DSS: Payment Card Industry Data Security Standard.")

    doc.add_heading("Appendix B: Analysis & Design Models", level=1)
    doc.add_paragraph(
        "All Phase 2 diagrams are located in folders 02 through 06: Use Case Diagrams (UC0–UC7), Activity Diagrams (AD1–AD12), Updated Domain Class Diagrams (CD1–CD2), "
        "24-Table 3NF ERD (ERD_Relational_Schema_v2.png), SSDs (SSD1–SSD4), Sequence Diagrams (SD1–SD6), System Architecture (ARCH1–ARCH3), "
        "MVC Implementation Class Diagrams & Design Patterns (MVC_CD1–2, DP_Applied_Design_Patterns), and Bonus Object & Communication Diagrams (OBJ1–2, COMM1–3)."
    )
    arch_img = os.path.join(BASE, "04_System_Architecture", "ARCH1_System_Layered_Architecture.png")
    if os.path.exists(arch_img):
        doc.add_picture(arch_img, width=Inches(6.3))
        cap = doc.add_paragraph("Figure B-1: FreshCart 4-Tier Layered, MVC & Event-Driven System Architecture")
        cap.alignment = WD_ALIGN_PARAGRAPH.CENTER

    doc.add_heading("Appendix C: To Be Determined List", level=1)
    doc.add_paragraph("All Phase 1 TBDs (payment gateway adapter design, SMS/OTP delivery simulation, database engine target, and Jira sprint allocation) have been resolved in Phase 2 Release 2.0.")

    doc.save(OUT_DOCX)

    # Companion Markdown mirror
    md_lines = [
        "# Software Requirements Specification (IEEE Std 830-1998 — v2.0)",
        "## FreshCart — Online Food Shopping Platform",
        "- **Format:** Matches official `Project/SRS_template-ieee.docx` (Sections 1–6 + Appendices A, B, C + Revision History)",
        "- **Word Document:** [Software_Requirements_Specification_IEEE_v2.docx](Software_Requirements_Specification_IEEE_v2.docx)",
        "- **Jira Backlog:** [Jira_Backlog_Import.csv](Jira_Backlog_Import.csv) (`FC` Project Key: 8 Epics, 22 Stories, Sprints 1–4)",
        "- **Scope Covered:** All 41 Functional Requirements (`FR-1`..`FR-41`), 30 Non-Functional Requirements (`NFR-1`..`NFR-30`), 8 MVC Modules, and 4 Design Patterns.",
    ]
    with open(OUT_MD, "w", encoding="utf-8") as f:
        f.write("\n".join(md_lines))
    print(f"GENERATED_SRS_OK -> {OUT_DOCX}")


if __name__ == "__main__":
    build_srs()
