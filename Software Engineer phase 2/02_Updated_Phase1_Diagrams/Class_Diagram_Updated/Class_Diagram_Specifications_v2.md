# Updated Domain Class Diagram Specifications (v2.0)
## FreshCart Online Food Shopping Platform
**Phase 1 Gaps Fixed:**
1. **`CD1_Updated_Users_Catalogue_Cart.png`**: Added `ProductImage` (1-to-many composition from `Product`), `Product.effectivePrice()`, `Product.isLowStock()`, and `User.lockedUntil` matching the final SQLite/PostgreSQL schema and Python models.
2. **`CD2_Updated_Orders_Payment_Delivery_Support.png`**: Added **`TicketResponse`** (linked to `SupportTicket` via composition), **`AuditLog`** (`NFR-27`), and **`Report`** (`FR-39`, referenced in Phase 1 `Administrator.generateReport()`), plus fixed connector routing so zero labels clip.

## Class Traceability to Phase 2 Implementation
- `app/models/user_models.py`: `User` (ABC), `Customer`, `Vendor`, `DeliveryAgent`, `Administrator`, `Address`, `VerificationCode`
- `app/models/catalogue_models.py`: `Category`, `Product`, `ProductImage`, `ProductReview`
- `app/models/commerce_models.py`: `ShoppingCart`, `CartItem`, `DeliveryTimeSlot`, `Promotion`, `Order`, `OrderItem`, `Payment`, `Invoice`, `Refund`, `Delivery`, `SupportTicket`, `TicketResponse`, `Notification`, `AuditLog`
- `app/patterns/factory.py`: `ReportGenerator` (`SalesReportGenerator`, `OrderReportGenerator`, `RevenueReportGenerator`, `UserActivityReportGenerator`)
