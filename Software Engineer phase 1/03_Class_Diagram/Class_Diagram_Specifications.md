# Class Diagram Specifications
## Online Food Shopping Platform (Phase 1)
**Standard:** UML 2.5 / Lecture 5 & 6, Tutorial 4 & 5 Aligned  
**Source Document:** Software Requirements Specification (IEEE 830), Version 1.0  

---

## 1. Object-Oriented Design Perspectives
As defined in **Tutorial 4 & 5 (Slide 7)**, class diagrams can be constructed from three distinct perspectives:
1. **Conceptual Perspective:** Captures domain abstractions (nouns in the problem space such as *Customer*, *Product*, *Order*).
2. **Specification Perspective:** Focuses on class contracts, public interfaces, attribute types, method signatures, encapsulation, and associations without binding to specific implementation code.
3. **Implementation Perspective:** Translates designs into concrete programming language structures (e.g., Java, Python, C# classes).

The Class Diagrams presented here adopt the **Specification Perspective**, serving as the architectural blueprint that links the SRS functional requirements directly to the object-oriented codebase.

---

## 2. UML Notation and Relationship Rules
In strict compliance with **Tutorial 4 & 5 (Slide 8–14)**:

| Relationship Type | Notation / Line Style | UML Symbol / Adornment | Meaning & Semantics | Example in Platform |
| :--- | :--- | :--- | :--- | :--- |
| **Inheritance (Generalization)** | Solid line | Hollow triangle pointing to parent | Represents an "is-a" taxonomic relationship where child classes inherit parent attributes and methods. | `Customer`, `Vendor`, `DeliveryAgent`, `Administrator` extend `User`. |
| **Composition** | Solid line | Filled black diamond at the whole end | Strong "part-of" ownership where components cannot exist without the whole (existential dependency). Destruction of whole cascades to parts. | `Customer` $\blacklozenge\text{---}$ `Cart`; `Cart` $\blacklozenge\text{---}$ `CartItem`; `Order` $\blacklozenge\text{---}$ `OrderItem`. |
| **Aggregation** | Solid line | Hollow diamond at the whole end | Weak "part-of" relationship where parts can exist independently of the container. | Department containing faculty members; User grouping independent addresses. |
| **Association** | Solid line | Plain line with multiplicity numbers | Structural link indicating that instances communicate or reference each other. Labeled with an active verb or verb phrase. | `Customer` places `Order` (`1` to `0..*`); `Vendor` sells `Product` (`1` to `0..*`). |
| **Dependency** | Dashed line | Open arrowhead pointing to provider | A transient relationship where an operation of the dependent class relies on the provider. | `Payment` $\dashrightarrow$ `PaymentGateway`; `Delivery` $\dashrightarrow$ `MapService`. |
| **Realization (Interface)** | Dashed line | Hollow triangle pointing to interface | A class or service implementing an abstract interface contract. | Implementation of external service adapters. |

### Visibility Indicators
- `+` **Public:** Accessible by any class in the system.
- `-` **Private:** Encapsulated within the class; accessible only via internal operations or getters/setters.
- `#` **Protected:** Accessible within the class hierarchy (subclasses).

---

## 3. Structural Decomposition
To ensure readability and prevent diagrammatic congestion, the domain model is partitioned into two complementary class diagrams:
- **Class Diagram 1: Users, Product Catalogue, and Shopping Cart**
- **Class Diagram 2: Orders, Payment Processing, Delivery Logistics, and Customer Support**

---

## 4. Class Diagram 1: Users, Product Catalogue, and Shopping Cart
Focuses on user inheritance, authentication verification, category taxonomy, merchant products, reviews, and persistent shopping carts.

![Class Diagram 1 Users Catalogue Cart](CD1_Users_Catalogue_Cart.png)

### 4.1 Class Definitions (Subsystem 1)

#### `User` (Abstract Class)
- **Stereotype:** `{abstract}`
- **Attributes:**
  - `- userId: int`
  - `- fullName: String`
  - `- email: String`
  - `- phone: String`
  - `- passwordHash: String`
  - `- preferredLanguage: String`
  - `- status: String`
  - `- isVerified: boolean`
  - `- failedAttempts: int`
- **Operations:**
  - `+ register(): void`
  - `+ verifyAccount(code: String): boolean`
  - `+ login(id: String, pwd: String): boolean`
  - `+ logout(): void`
  - `+ resetPassword(): void`
  - `+ updateProfile(): void`

#### `Customer` (extends `User`)
- **Attributes:** `- consentGivenAt: DateTime`
- **Operations:**
  - `+ browseProducts(): List<Product>`
  - `+ searchProducts(keyword: String): List<Product>`
  - `+ placeOrder(): Order`
  - `+ trackOrder(orderId: int): String`
  - `+ cancelOrder(orderId: int): void`
  - `+ submitReview(p: Product, r: int, c: String): void`
  - `+ createTicket(): SupportTicket`

#### `Vendor` (extends `User`)
- **Attributes:** `- vendorId: int`, `- storeName: String`, `- status: String`
- **Operations:**
  - `+ addProduct(p: Product): void`
  - `+ editProduct(p: Product): void`
  - `+ removeProduct(id: int): void`
  - `+ updateStock(id: int, qty: int): void`
  - `+ acceptOrder(o: Order): void`
  - `+ rejectOrder(o: Order): void`

#### `DeliveryAgent` (extends `User`)
- **Attributes:** `- agentId: int`, `- vehicleType: String`, `- availability: String`, `- currentLat: double`, `- currentLng: double`
- **Operations:**
  - `+ viewAssignedOrders(): List<Order>`
  - `+ updateDeliveryStatus(status: String): void`
  - `+ shareLocation(): void`

#### `Administrator` (extends `User`)
- **Attributes:** `- adminId: int`
- **Operations:**
  - `+ manageUsers(): void`
  - `+ manageCategories(): void`
  - `+ assignOrder(o: Order, a: DeliveryAgent): void`
  - `+ managePromotions(): void`
  - `+ generateReport(type: String): Report`
  - `+ respondToTicket(t: SupportTicket): void`

#### `Product`
- **Attributes:**
  - `- productId: int`
  - `- name: String`
  - `- description: String`
  - `- brand: String`
  - `- price: double`
  - `- ingredients: String`
  - `- nutritionInfo: String`
  - `- allergenInfo: String`
  - `- expiryDate: Date`
  - `- stockQuantity: int`
  - `- lowStockThreshold: int`
  - `- availability: String`
  - `- avgRating: double`
- **Operations:**
  - `+ isInStock(): boolean`
  - `+ reduceStock(qty: int): void`
  - `+ markOutOfStock(): void`
  - `+ updateRating(): void`

#### `Cart` & `CartItem`
- **`Cart` Attributes:** `- cartId: int`, `- updatedAt: DateTime`
- **`Cart` Operations:**
  - `+ addItem(p: Product, q: int): void`
  - `+ updateQuantity(p: Product, q: int): void`
  - `+ removeItem(p: Product): void`
  - `+ calculateTotals(): double`
  - `+ clear(): void`
- **`CartItem` Attributes:** `- quantity: int`
- **`CartItem` Operations:** `+ getLineTotal(): double`

---

## 5. Class Diagram 2: Orders, Payment, Delivery, and Support
Models transactional fulfillment, financial settlements, courier dispatching, and ticketing.

![Class Diagram 2 Orders Payment Delivery Support](CD2_Orders_Payment_Delivery_Support.png)

### 5.1 Class Definitions (Subsystem 2)

#### `Order`
- **Attributes:**
  - `- orderId: int`
  - `- orderNumber: String`
  - `- status: String`
  - `- subtotal: double`
  - `- taxAmount: double`
  - `- deliveryFee: double`
  - `- discountAmount: double`
  - `- totalAmount: double`
  - `- placedAt: DateTime`
- **Operations:**
  - `+ confirm(): void`
  - `+ cancel(reason: String): void`
  - `+ updateStatus(status: String): void`
  - `+ calculateTotal(): double`
  - `+ generateInvoice(): Invoice`

#### `OrderItem`
- **Attributes:** `- orderItemId: int`, `- quantity: int`, `- unitPrice: double`, `- lineTotal: double`
- **Operations:** `+ getLineTotal(): double`

#### `Payment`
- **Attributes:**
  - `- paymentId: int`
  - `- method: String`
  - `- amount: double`
  - `- status: String`
  - `- gatewayTransactionId: String`
  - `- paidAt: DateTime`
- **Operations:**
  - `+ process(): boolean`
  - `+ markSuccess(): void`
  - `+ markFailed(): void`

#### `Invoice`
- **Attributes:** `- invoiceId: int`, `- invoiceNumber: String`, `- issuedAt: DateTime`, `- totalAmount: double`
- **Operations:** `+ generate(): void`, `+ download(): File`

#### `Delivery`
- **Attributes:**
  - `- deliveryId: int`
  - `- status: String`
  - `- assignedAt: DateTime`
  - `- pickedUpAt: DateTime`
  - `- deliveredAt: DateTime`
  - `- eta: DateTime`
- **Operations:**
  - `+ assign(a: DeliveryAgent): void`
  - `+ updateStatus(status: String): void`
  - `+ getEta(): DateTime`

#### `Refund`
- **Attributes:** `- refundId: int`, `- amount: double`, `- reason: String`, `- status: String`, `- processedAt: DateTime`
- **Operations:** `+ request(): void`, `+ process(): boolean`

#### `SupportTicket`
- **Attributes:**
  - `- ticketId: int`
  - `- ticketType: String`
  - `- issueCategory: String`
  - `- subject: String`
  - `- description: String`
  - `- status: String`
  - `- createdAt: DateTime`
- **Operations:**
  - `+ create(): void`
  - `+ updateStatus(status: String): void`
  - `+ respond(msg: String): void`

#### External Service Interfaces (`«interface»`)
- **`PaymentGateway`:** `+ charge(amount: double): boolean`, `+ refund(txId: String): boolean`
- **`MapService`:** `+ geocode(addr: String): Point`, `+ getRoute(a: Point, b: Point): Route`
- **`NotificationService`:** `+ sendSms(to: String, msg: String): void`, `+ sendEmail(to: String, msg: String): void`, `+ sendPush(to: String, msg: String): void`
