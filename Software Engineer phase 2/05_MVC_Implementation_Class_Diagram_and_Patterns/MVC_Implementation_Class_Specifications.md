# MVC Implementation Class Diagram Specifications
## FreshCart Online Food Shopping Platform (Phase 2)

This folder translates the Phase 1 specification-level class diagrams into concrete **Implementation Perspective** UML diagrams reflecting the exact Python classes, stereotypes (`«Controller»`, `«Service»`, `«Model»`, `«View»`), method signatures, and module boundaries inside `implementation/app/`.

## Included Diagrams
1. **`MVC_CD1_Core_Auth_Catalogue_Cart.png`**: Maps Modules 1–3 (`Auth`, `Catalogue`, `Cart`) across Views, Controllers, Services, and Models.
2. **`MVC_CD2_Checkout_Orders_Delivery_Vendor_Admin.png`**: Maps Modules 4–8 (`Checkout`, `Orders`, `Vendor`, `Delivery`, `Admin & Support`).
3. **`DP_Applied_Design_Patterns.png`**: Detailed UML class breakdown of the 4 implemented Design Patterns (`Singleton`, `Observer`, `Strategy`, `Factory Method`).

## Module Inventory (8 Implemented & Tested Modules)
1. **Authentication & Account Module** (`auth_controller.py`, `auth_service.py`, `user_models.py`)
2. **Product Catalogue & Reviews Module** (`catalogue_controller.py`, `catalogue_service.py`, `catalogue_models.py`)
3. **Shopping Cart Module** (`cart_checkout_controller.py`, `cart_service.py`, `commerce_models.py`)
4. **Checkout, Promotions & Payment Module** (`cart_checkout_controller.py`, `checkout_service.py`, `strategy.py`, `factory.py`)
5. **Order Tracking, Reorder & Refund Module** (`orders_controller.py`, `order_service.py`, `commerce_models.py`)
6. **Vendor Store & Inventory Alert Module** (`operations_controller.py`, `vendor_service.py`, `observer.py`)
7. **Delivery Logistics & GPS Module** (`operations_controller.py`, `delivery_service.py`, `commerce_models.py`)
8. **Administration, Reporting & Support Module** (`operations_controller.py`, `admin_support_service.py`, `factory.py`)
