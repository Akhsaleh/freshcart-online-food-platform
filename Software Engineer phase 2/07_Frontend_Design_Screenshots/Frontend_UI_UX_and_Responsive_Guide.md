# Frontend UI/UX & Responsive Design Guide
## FreshCart Online Food Shopping Platform (HTML5 + Bootstrap 5.3)

All views inside `implementation/app/templates/` are implemented with **HTML5**, **Bootstrap 5.3.3** (both `bootstrap.min.css` and `bootstrap.rtl.min.css` bundled offline in `static/vendor/`), **Bootstrap Icons**, and custom CSS (`static/css/app.css`).

---

## 1. Responsive Breakpoints & Mobile Compatibility (Bonus)
- **Desktop (`>= 992px`, `1440x900`):** 4-column product grids (`col-lg-3`), horizontal navbar with search bar, side-by-side filter/checkout panels, and multi-column KPI tables.
- **Tablet (`768px–991px`):** 2-column grids (`col-sm-6`) with collapsible navbar menu.
- **Mobile (`< 768px`, `390x844`):** Single-column responsive cards (`col-12`), scrollable tables (`table-responsive`), and a fixed **Mobile Bottom Navigation Bar** (`.mobile-bottom-nav d-md-none`) providing thumb-friendly access to Home, Catalogue, Cart, and Orders.

---

## 2. Bilingual English (LTR) & Arabic (RTL) Support (`NFR-17`)
- Clicking the navbar language toggle (`/language/ar` or `/language/en`) switches `<html lang="ar" dir="rtl">` and dynamically loads `bootstrap.rtl.min.css` together with Arabic category/product names (`name_ar`, `description_ar`).

---

## 3. Captured UI Screenshot Gallery (`screenshots/`)
| View | Desktop File | Mobile / RTL File | Covered SRS Requirements |
| :--- | :--- | :--- | :--- |
| Storefront Home | `01_desktop_home.png` | `14_mobile_home.png`, `13_desktop_arabic_rtl.png` | `FR-6`, `NFR-16`, `NFR-17`, `NFR-21` |
| Catalogue & Filters | `02_desktop_catalogue_filtered.png` | — | `FR-6`, `FR-7`, `FR-8`, `NFR-2` |
| Product Detail & Nutrition | `03_desktop_product_detail_nutrition.png` | `15_mobile_product_detail.png` | `FR-9`, `FR-10`, `NFR-29` |
| Login & Demo Roles | `04_desktop_login_roles.png` | — | `FR-3`, `NFR-6`, `NFR-8`, `NFR-9` |
| Shopping Cart | `05_desktop_cart.png` | `16_mobile_cart.png` | `FR-11`..`FR-14` |
| Checkout & Promo | `06_desktop_checkout_promo.png` | — | `FR-15`..`FR-22`, `NFR-7` |
| Real-Time Order Tracking | `07_desktop_order_tracking.png` | `17_mobile_order_tracking.png` | `FR-24`, `FR-25`, `FR-28`, `FR-31` |
| Electronic Tax Invoice | `08_desktop_invoice.png` | — | `FR-23` |
| Vendor Hub & Alerts | `09_desktop_vendor_hub.png` | — | `FR-32`..`FR-35` |
| Delivery Agent Portal | `10_desktop_delivery_portal.png` | — | `FR-30`, `FR-31` |
| Admin Analytics Console | `11_desktop_admin_analytics.png` | — | `FR-29`, `FR-36`..`FR-39` |
| Customer Support Tickets | `12_desktop_support_tickets.png` | — | `FR-40`, `FR-41` |
