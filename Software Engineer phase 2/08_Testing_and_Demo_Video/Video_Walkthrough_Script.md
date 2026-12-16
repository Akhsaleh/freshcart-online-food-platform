# Manual Test Execution Video Walkthrough Script
## File: `Manual_Test_Execution_Demo.mp4`

This screen-recorded live browser walkthrough demonstrates manual execution of core test cases across all 8 MVC modules, design patterns, negative security validations, Arabic RTL switching, and Mobile responsive layout (`390x844`).

| Sequence | Test Case ID | Live Demonstrated Action | Verified Outcome |
| :---: | :---: | :--- | :--- |
| 1 | `TC-09` | Open FreshCart Storefront (`1440x900`) | Categories & rated products render in < 1s |
| 2 | `TC-03` / `TC-05` | Navigate to `/login`; submit wrong password | Rejection alert + remaining attempt counter displayed |
| 3 | `TC-03` | Sign in as Customer (`Sara Ahmed`) | RBAC session initialized; Customer nav active |
| 4 | `TC-09` | Filter catalogue (`In-Stock Only`, `Price: Low to High`) | Filtered product grid renders |
| 5 | `TC-09` | Open Product #3 Detail | Nutrition facts, Allergen warnings & Expiry date displayed |
| 6 | `TC-13` | Add 3x Organic Tomatoes to Cart | DB Cart persists & auto-calculates 14% VAT + delivery |
| 7 | `TC-16` | Apply `WELCOME10` promo & pay via Credit Card (`4242`) | 10% Discount applied, Order confirmed & E-Invoice generated |
| 8 | `TC-23` | Submit Customer Support Ticket (`/support`) | Ticket `TKT-...` created and listed |
| 9 | `TC-20` / `TC-21` | Sign in as Vendor; view Low-Stock Observer alerts & Accept order | Order moves `Confirmed -> Preparing` |
| 10 | `TC-23` | Sign in as Admin (`/admin`); inspect ReportGeneratorFactory | Sales report KPIs & dispatch console verified |
| 11 | `TC-22` | Sign in as Delivery Agent (`/delivery`) | Assigned orders, vehicle plate & GPS/COD controls shown |
| 12 | `TC-10` | Toggle Arabic RTL (`/language/ar`) | `<html dir="rtl">` + `bootstrap.rtl.min.css` active |
| 13 | `NFR-21` | Resize viewport to Mobile (`390x844`) | Responsive grid & bottom mobile nav verified |
