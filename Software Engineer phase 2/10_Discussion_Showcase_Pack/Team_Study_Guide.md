# Team Study Guide — FreshCart Phase 2 Discussion Showcase Pack
**How to Use This Folder:** Share this entire `10_Discussion_Showcase_Pack/` folder with your team! Every diagram is numbered `01_` through `12_` in the exact order you should walk through during the TA discussion — following **one connected end-to-end story (Customer Checkout & Payment)** from Requirements down to Code & Runtime.

---

## 1. Diagram-by-Diagram Study Notes & Talking Points

| # | File | Diagram Type | Key UML Notation & What to Say to the TA |
| :-: | :--- | :--- | :--- |
| **01** | `01_UseCase_UC3_Checkout_and_Payment.png` | **Use Case Diagram** *(Phase 1 Updated)* | Point out primary actor (`Customer`) on the left, secondary actors (`Payment Gateway`, `SMS/Email Service`) on the right, `«include»` dashed arrow (`Place Order` includes `Make Payment`), and `«extend»` with guards (`Apply Promo Code`, `Online Payment`, `COD`). Mention you expanded Phase 1 from 5 to **10 formal use-case descriptions**. |
| **02** | `02_Activity_AD5_Checkout_Payment_Place_Order.png` | **Activity Diagram** *(Phase 1 Updated)* | Highlight the 3 **swimlanes** (`Customer`, `System`, `Payment Gateway`), decision diamonds with Boolean guards (`[valid?]`), and **Fork / Join bars** showing parallel invoice notification + vendor alert + stock decrement. |
| **03** | `03_Activity_AD12_Admin_Phase1_Fix.png` | **Activity Diagram** *(Phase 1 Gap Fixed)* | Explain that Phase 1 lacked an activity diagram for `FR-36/FR-37` (Admin managing users, categories, and vendors), so we created `AD12` in Phase 2 to achieve 100% traceability. |
| **04** | `04_ERD_v2_All_24_Tables.png` | **Updated Database ERD** *(Phase 1 Fixed)* | Explain that Phase 1's ERD missed 7 tables from `schema.sql` (`customers`, `vendors`, `delivery_agents`, `notifications`, `product_images`, `ticket_responses`, `audit_logs`). This updated v2 ERD displays **all 24 tables in 3NF** grouped into 4 bands with PK/FK/UQ keys and exact cardinalities. |
| **05** | `05_ClassDiagram_CD2_Updated.png` | **Updated Domain Class Diagram** | Show the 3 compartments (`name`, `attributes`, `methods`), visibility (`+`, `-`), **composition** (`Order ◆— OrderItem`, `SupportTicket ◆— TicketResponse`), `«interface» PaymentGateway` dependency, and newly added classes (`TicketResponse`, `AuditLog`, `Report`). |
| **06** | `06_SSD2_Browse_Cart_Checkout.png` | **System Sequence Diagram (SSD)** | Emphasize that an SSD is **black-box**: only `Customer` ↔ `:FreshCartSystem` appear, showing external system calls (`searchProducts`, `addToCart`, `validatePromoCode`, `placeOrder`) and return messages without internal classes. |
| **07** | `07_Sequence_SD2_Checkout_Strategy_Observer.png` | **Detailed Sequence Diagram** | Now show the **white-box** internals: `CheckoutController` → `CheckoutService` → `PaymentProcessorFactory` → `PaymentStrategy` → `DatabaseManager` → `EventManager`, with activation bars, dashed returns, and the `alt [payResult.success == True]` fragment. |
| **08** | `08_Architecture_ARCH1_Layered_MVC_EventBus.png` | **System Architecture** | Name the Lecture 8 styles applied: **4-Tier Layered**, **MVC**, **Client-Server**, and **Publish-Subscribe (Event Bus)**, plus how they satisfy NFRs (RBAC, PCI-DSS tokenization, 3NF ACID transactions, RTL UI). |
| **09** | `09_MVC_Implementation_CD2.png` | **MVC Implementation Class Diagram** | Show `«View»` (Bootstrap/Jinja2 HTML), `«Controller»` (Flask Blueprints), `«Service»` (business logic), and `«Model»` stereotypes mapping 1:1 to `implementation/app/`. |
| **10** | `10_DesignPatterns_4_Patterns_Bonus.png` | **Design Patterns UML** *(Bonus)* | Present all **4 implemented patterns** (`app/patterns/`): **Singleton** (`DatabaseManager`, `AppConfig`), **Observer** (`EventManager` + `NotificationObserver`, `AuditLogObserver`, `InventoryAlertObserver`), **Strategy** (`PaymentStrategy` + `DiscountStrategy`), and **Factory Method** (`PaymentProcessorFactory`, `ReportGeneratorFactory`). |
| **11** | `11_ObjectDiagram_OBJ1_Checkout_Bonus.png` | **Object Diagram** *(Bonus)* | Explain Lecture 7 notation: underlined `object : Class` boxes (`sara : Customer`, `ord1004 : Order`), concrete runtime slot values (`WELCOME10`, `132.73 EGP`), and plain object links (no multiplicities). |
| **12** | `12_CommunicationDiagram_COMM1_Checkout_Bonus.png` | **Communication Diagram** *(Bonus)* | Contrast with `SD2`: models the same checkout collaboration using explicit **association links** and **nested decimal numbering** (`1:`, `1.1:`, `1.1.1:`–`1.1.4:`) per Tutorial 7. |

---

## 2. Quick Live Demo Checklist (Run Alongside the Diagrams)
```powershell
cd "implementation"
python -m pytest -v     # Shows 36/36 tests passing
python run.py           # Open http://127.0.0.1:5055
```
1. **Login (`/login`):** Try a wrong password first (shows 5-attempt lockout guard), then click **Customer** demo login (`Password123!`).
2. **Checkout Flow:** Browse/inspect nutrition & allergens → Add to Cart → Apply `WELCOME10` → Try Card `0000` (decline) then `4242` (places order + opens printable **E-Invoice**) → Show **Cancel Order & Auto Refund**.
3. **Other Roles:** Click **Vendor** (Low-Stock Observer alert & Accept order) → **Admin** (`ReportGeneratorFactory` Sales/Orders/Revenue/Users + CSV export & Dispatch) → **Delivery Agent** (GPS & COD settlement).
4. **Bonus Polish:** Toggle **العربية** (`dir="rtl"`), toggle Mobile viewport (`F12` → `390×844`), show Jira board (`01_SRS_and_Jira/`), show `git log --graph --oneline --all`, play `Manual_Test_Execution_Demo.mp4`, and present the printed A1 Poster (`09_Project_Poster_Bonus/`).
