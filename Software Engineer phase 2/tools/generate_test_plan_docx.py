"""Generate Formal Software Test Plan & Complete 36-Row Test Cases Table (.docx & .md)
aligned with ECU Lecture 10 & Lecture 11 (Black-Box EP/BVA/Use-Case & White-Box Coverage)."""

from __future__ import annotations

import os
from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Inches, Pt, RGBColor
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

BASE = r"c:\Users\PC\Desktop\ECU\Software Engineering_\Project\Software Engineer phase 2"
OUT_DOCX = os.path.join(BASE, "08_Testing_and_Demo_Video", "Test_Plan_and_Test_Cases.docx")
OUT_MD = os.path.join(BASE, "08_Testing_and_Demo_Video", "Test_Plan_and_Test_Cases.md")

TEST_CASES = [
    ("TC-01", "Design Patterns", "Singleton Identity (DatabaseManager & AppConfig)", "Black-Box / Unit", "App initialized", "Call get_instance() twice", "Returns identical instance (`is`)", "Both calls returned exact same object reference", "Pass"),
    ("TC-02", "Auth (FR-1, NFR-30)", "Register without Egypt Law 151 Consent", "EP (Invalid)", "On /register", "Submit form without consent checkbox", "Registration blocked; consent error shown", "Blocked with 'consent is required'", "Pass"),
    ("TC-03", "Auth (FR-1, FR-2)", "Register, OTP Verify & Login", "Use-Case", "On /register", "Register valid user, enter 6-digit OTP, sign in", "Account Activated; login succeeds", "Verified and welcomed 'Nadia Ali'", "Pass"),
    ("TC-04", "Auth (FR-1)", "Duplicate Email Registration Guard", "EP (Invalid)", "customer@freshcart.eg exists", "Submit /register with existing email", "Reject duplicate email", "Returned 'already exists' error", "Pass"),
    ("TC-05", "Auth (FR-3, NFR-9)", "5 Consecutive Failed Logins Lockout", "BVA (4 vs 5)", "Active user", "Submit wrong password 5 times, then valid password", "Account locks on 5th failure for 15 min", "Locked on 5th failure; valid pwd rejected", "Pass"),
    ("TC-06", "Auth (FR-4)", "Password Reset via OTP", "Use-Case", "Existing user", "Request reset OTP, confirm new password, login", "Password updated; login succeeds", "Login with new password succeeded", "Pass"),
    ("TC-07", "Auth (NFR-10)", "30-Minute Session Inactivity Timeout", "BVA (35 > 30m)", "Logged in user", "Set last_activity = now - 35 min, GET /orders", "Session cleared & redirected to /login", "Redirected with timeout warning", "Pass"),
    ("TC-08", "Auth (NFR-8)", "RBAC Role Access Enforcement", "EP (Unauthorized)", "Logged in as Customer", "GET /admin, /vendor, /delivery", "HTTP 403 Forbidden returned", "All 3 endpoints returned HTTP 403", "Pass"),
    ("TC-09", "Catalogue (FR-6..9)", "Search, Multi-Filter, Sort & Food Safety Info", "Use-Case / EP", "Seeded products", "Search 'Tomatoes', filter Dairy/In-Stock, open #3", "Matching items & allergens/nutrition shown", "Displayed 'Contains: Dairy (Lactose)'", "Pass"),
    ("TC-10", "UI / i18n (NFR-17)", "Arabic RTL & English LTR Language Toggle", "Use-Case", "Any page", "GET /language/ar then /language/en", "HTML dir='rtl' + Arabic text, then LTR", "dir='rtl' and Arabic brand rendered", "Pass"),
    ("TC-11", "Catalogue (FR-10)", "Verified Purchase Review Submission", "Use-Case", "Delivered order #1", "POST 5-star review on Product #12", "Review saved; avg_rating updated", "Published review on Product #12 page", "Pass"),
    ("TC-12", "Cart (FR-11, FR-34)", "Add Out-of-Stock Product Blocked", "EP (Invalid)", "Product #7 qty=0", "POST /cart/add product_id=7", "Rejected with Out of Stock message", "Blocked with 'Out of Stock' alert", "Pass"),
    ("TC-13", "Cart (FR-11..14)", "Stock Boundary Check & Cart Persistence", "BVA (qty > stock)", "Product #4 stock=3", "Add qty=4 (fail), add 2x Tomatoes (70 EGP)", "BVA blocks 4; DB cart shows 70.00 EGP", "Blocked 4; persisted 70.00 EGP cart", "Pass"),
    ("TC-14", "Design Patterns", "PaymentStrategy, DiscountStrategy & Factories", "White-Box / Unit", "Pattern classes", "Test Card 4242/0000, % cap, Fixed, 4 Reports", "Expected strategies & calculations", "All assertions passed (100% branch)", "Pass"),
    ("TC-15", "Design Patterns", "EventManager Observer Broadcast", "White-Box / Unit", "SpyObserver attached", "Call notify('ORDER_PLACED', payload)", "Observer.update() invoked once", "Spy recorded 1 event payload", "Pass"),
    ("TC-16", "Checkout (FR-15..23)", "Promo Validation, Card Decline & Tax Invoice", "Use-Case + Neg", "Cart >= 100 EGP", "Try EXPIRED5, apply WELCOME10, card 0000 -> 4242", "Expired & 0000 fail; 4242 creates Order + Invoice", "Confirmed order + E-Invoice rendered", "Pass"),
    ("TC-17", "Orders (FR-24, FR-28)", "Cancel Confirmed Paid Order -> Refund & Stock", "Use-Case", "Confirmed online order", "POST /orders/{id}/cancel", "Order Cancelled, stock restored, refund row", "Stock 46->48 restored; Refund Completed", "Pass"),
    ("TC-18", "Orders (FR-28)", "Block Cancellation of Dispatched Order", "EP (Invalid State)", "Order #2 OutForDelivery", "POST /orders/2/cancel", "Refuse cancel; prompt Support Ticket", "Returned 'already been dispatched'", "Pass"),
    ("TC-19", "Orders (FR-27)", "1-Click Reorder Previous Delivered Order", "Use-Case", "Delivered order #1", "POST /orders/1/reorder", "In-stock items copied to active cart", "All items added to cart", "Pass"),
    ("TC-20", "Vendor (FR-34, FR-35)", "Stock=0 Out-of-Stock & Low-Stock Observer", "BVA (0 & <=5)", "Logged in as Vendor", "Set stock=0 then stock=3", "OUT_OF_STOCK_ALERT & LOW_STOCK_ALERT saved", "Both Observer alert rows verified in DB", "Pass"),
    ("TC-21", "Vendor (FR-32, FR-33)", "Create Product & Accept/Ready Order", "Use-Case", "Confirmed order", "Add product; click Accept -> Mark Ready", "Status moves Confirmed -> Preparing -> ReadyForPickup", "Product listed; order ReadyForPickup", "Pass"),
    ("TC-22", "Delivery (FR-29..31)", "Admin Dispatch & Courier Delivers COD Order", "Use-Case", "Ready order #3 & COD #2", "Assign #3; Courier marks #2 Delivered", "Assignment saved; COD #2 payment_status=Paid", "Order #2 Delivered & Payment Paid", "Pass"),
    ("TC-23", "Admin/Support (FR-36..41)", "4 Factory Reports + CSV, Users, Promos, Tickets", "System / E2E", "Customer & Admin", "Open ticket; run 4 reports/CSV, add cat/promo, resolve ticket", "All 4 reports, CSVs, admin actions & reply succeed", "Ticket Resolved; 4 CSV exports valid", "Pass"),
    ("TC-24", "Profile (FR-5)", "Update Profile & Add Delivery Address", "Use-Case", "Logged in Customer", "Update name & add Zamalek address", "Profile & new address persisted", "New address displayed in address book", "Pass"),
    ("TC-25", "Cart (FR-12, FR-13)", "Update Cart Qty & Remove Item", "Use-Case", "Item in cart", "Set qty=3 then click Remove", "Subtotal updates to 105.00 then empty cart", "Totals recalculated & item removed", "Pass"),
    ("TC-26", "Cart (FR-13)", "Free Delivery Threshold Boundary (>=400 EGP)", "BVA (470 >= 400)", "Cart empty", "Add 2x Olive Oil (470.00 EGP)", "Delivery fee drops to FREE (0.00 EGP)", "Cart displayed FREE delivery", "Pass"),
    ("TC-27", "Checkout (FR-17)", "Promo Below Minimum Order Boundary", "BVA (70 < 250)", "Cart = 70 EGP", "Apply promo SAVE50 (min 250 EGP)", "Rejected with minimum amount message", "Returned 'Minimum order amount is 250.00'", "Pass"),
    ("TC-28", "Checkout (FR-20, FR-21)", "Digital Wallet Payment Strategy", "EP (Valid)", "Cart non-empty", "Checkout with DigitalWallet", "Wallet strategy authorizes & marks Paid", "Order showed DigitalWallet (Paid)", "Pass"),
    ("TC-29", "Vendor (FR-33, FR-24)", "Vendor Rejects Paid Order -> Auto Refund", "Use-Case", "Confirmed Paid order", "Vendor clicks Reject on order", "Order Rejected & Payment Refunded", "Status Rejected & payment_status Refunded", "Pass"),
    ("TC-30", "Vendor (FR-32)", "Vendor Edit Price & Archive Product", "Use-Case", "Vendor logged in", "Edit Product #1 price; archive Product #2", "Price updated; archived product hidden", "Updated & archived successfully", "Pass"),
    ("TC-31", "Delivery (FR-30, FR-31)", "Courier GPS Coordinates & ETA Update", "Use-Case", "Assigned delivery", "POST OutForDelivery with lat/lng & note", "GPS & 15-min ETA persisted", "Order status updated to OutForDelivery", "Pass"),
    ("TC-32", "Delivery (FR-30)", "Delivery Agent Toggle Availability", "State Transition", "Agent logged in", "POST /delivery/toggle-availability twice", "Toggles Available -> Offline -> Available", "State toggled cleanly", "Pass"),
    ("TC-33", "Catalogue (FR-10)", "Block Review Without Prior Delivered Order", "EP (Invalid)", "Customer w/o #10", "POST review on unpurchased Product #10", "Review rejected", "Returned 'only review from delivered order'", "Pass"),
    ("TC-34", "Notifications (FR-26)", "Notification Center & Mark Read", "Use-Case", "Unread alerts exist", "GET /notifications", "Observer notifications listed & marked read", "Alerts displayed and cleared unread count", "Pass"),
    ("TC-35", "Security (NFR-11)", "CSRF Token Guard Rejects Forged POST", "Security Test", "CSRF enabled", "POST /login without csrf_token", "HTTP 400 Bad Request returned", "Returned HTTP 400", "Pass"),
    ("TC-36", "Security (NFR-11)", "SQL Injection & Stored XSS Protection", "Security Test", "Active app", "Search `' OR '1'='1`; submit `<script>` ticket", "Zero SQL bypass; `<script>` HTML-escaped", "0 SQL matches; escaped `&lt;script&gt;`", "Pass"),
]


def shade(cell, color):
    shd = OxmlElement("w:shd")
    shd.set(qn("w:fill"), color)
    cell._tc.get_or_add_tcPr().append(shd)


def build_test_plan():
    doc = Document()
    doc.styles["Normal"].font.name = "Calibri"
    doc.styles["Normal"].font.size = Pt(10)

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run("Software Test Plan & Executed Test Cases Report\nFreshCart — Online Food Shopping Platform (Phase 2)")
    r.bold = True
    r.font.size = Pt(18)
    r.font.color.rgb = RGBColor(15, 118, 110)

    doc.add_paragraph(
        "Aligned with ECU Software Engineering I Lecture 10 (Software Testing & Quality Factors) and Lecture 11 "
        "(Black-Box Equivalence Partitioning, Boundary Value Analysis, Use-Case Testing & White-Box Statement/Decision/Condition/Path Coverage)."
    )

    doc.add_heading("1. Test Strategy, Levels & Coverage Summary", level=1)
    for item in [
        "Verification vs. Validation: Static model/SRS traceability reviews verify Phase 1->2 alignment; dynamic automated & manual execution validates all 41 FRs and 30 NFRs.",
        "Test Levels Covered: Unit Testing (Singleton, Observer, Strategy, Factory classes), Integration Testing (Controller -> Service -> SQLite 24-table transactions), System Testing (End-to-End role flows), and Acceptance/UI Testing (Chrome CDP Desktop, Mobile 390x844, Arabic RTL).",
        "Execution Result: 36 / 36 Automated & Manual Test Cases PASSED (100% Pass Rate, 0 Failures) — verified via `pytest -v` (`test_execution_results.txt`) and recorded live in `Manual_Test_Execution_Demo.mp4`.",
    ]:
        doc.add_paragraph(item, style="List Bullet")

    doc.add_heading("2. Complete Test Cases Table (Standard Template — 36 Executed Cases)", level=1)
    tbl = doc.add_table(rows=1 + len(TEST_CASES), cols=9)
    tbl.style = "Table Grid"
    headers = ["TC ID", "Module / Ref", "Test Title", "Technique", "Preconditions", "Test Steps / Input", "Expected Result", "Actual Result", "Status"]
    widths = [0.55, 0.85, 1.15, 0.75, 0.85, 1.25, 1.15, 1.15, 0.50]
    for i, h in enumerate(headers):
        c = tbl.rows[0].cells[i]
        c.text = ""
        run = c.paragraphs[0].add_run(h)
        run.bold = True
        run.font.size = Pt(8)
        run.font.color.rgb = RGBColor(255, 255, 255)
        shade(c, "0F766E")
        c.width = Inches(widths[i])

    for r_idx, tc in enumerate(TEST_CASES):
        row_cells = tbl.rows[r_idx + 1].cells
        bg = "F8FAFC" if r_idx % 2 == 1 else "FFFFFF"
        for c_idx, val in enumerate(tc):
            row_cells[c_idx].text = ""
            run = row_cells[c_idx].paragraphs[0].add_run(val)
            run.font.size = Pt(7.8)
            if c_idx == 8:
                run.bold = True
                run.font.color.rgb = RGBColor(22, 101, 52)
                shade(row_cells[c_idx], "DCFCE7")
            else:
                shade(row_cells[c_idx], bg)
            row_cells[c_idx].width = Inches(widths[c_idx])

    doc.save(OUT_DOCX)

    # Companion Markdown table
    md = [
        "# Test Plan & Complete Test Cases Report (`TC-01` to `TC-36`)",
        "## FreshCart Online Food Shopping Platform — Phase 2",
        "**Execution Summary:** **36 / 36 Passed (100%)** | Log: [test_execution_results.txt](test_execution_results.txt) | Video: [Manual_Test_Execution_Demo.mp4](Manual_Test_Execution_Demo.mp4)",
        "",
        "| TC ID | Module / Ref | Test Title | Technique | Preconditions | Test Steps / Input | Expected Result | Actual Result | Status |",
        "| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :---: |",
    ]
    for tc in TEST_CASES:
        md.append("| " + " | ".join(tc) + " |")
    with open(OUT_MD, "w", encoding="utf-8") as f:
        f.write("\n".join(md))
    print(f"GENERATED_TEST_PLAN_OK -> {OUT_DOCX}")


if __name__ == "__main__":
    build_test_plan()
