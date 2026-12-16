# Additional UML Diagrams (Bonus Requirement)
## Object Diagrams & Communication (Collaboration) Diagrams
**Standard:** UML 2.5 / ECU Lecture 7 (Object Diagrams) & Tutorial 7 (Communication Diagrams)

---

## 1. Object Diagrams (Lecture 7)
Object diagrams show concrete runtime snapshots of instantiated objects (`objectName : ClassName`, underlined), actual attribute slot values, and plain association links.
- **`OBJ1_Active_Checkout_Snapshot.png`**: Runtime state when Customer `sara : Customer` checks out `item1 : CartItem` (3x `tomatoes : Product`), applying `welcome10 : Promotion` (`WELCOME10` = 10% off) in `slot1 : DeliveryTimeSlot`, resulting in `ord1004 : Order` (`132.73 EGP`), `pay1004 : Payment` (`Paid`), and `inv1004 : Invoice`.
- **`OBJ2_Order_Delivery_and_Support_Snapshot.png`**: Runtime snapshot of live order `ord1002 : Order` (`OutForDelivery`), assigned courier `karim : DeliveryAgent` (`CA-4821-EG`), GPS coordinates (`30.0412, 31.2248`), push notification `n2 : Notification`, and customer ticket `tkt1 : SupportTicket` with admin reply `resp1 : TicketResponse`.

---

## 2. Communication Diagrams (Tutorial 7)
Communication (Collaboration) diagrams depict object association links together with nested decimal sequence numbers (`1:`, `1.1:`, `1.1.1:`) and directional call arrows.
- **`COMM1_Place_Order_and_Payment.png`**: Collaboration across `c : Customer`, `ctrl : CheckoutController`, `svc : CheckoutService`, `cart : CartService`, `pf : PaymentProcessorFactory`, `db : DatabaseManager`, and `events : EventManager`.
- **`COMM2_Order_Fulfilment_and_Delivery.png`**: Multi-role collaboration across `v : Vendor`, `adm : Administrator`, `drv : DeliveryAgent`, `vs : VendorService`, `as : AdminSupportService`, `ds : DeliveryService`, and `db : DatabaseManager`.
- **`COMM3_Cancel_Order_and_Refund.png`**: Collaboration for pre-dispatch order cancellation, inventory restoration, `PaymentProcessorFactory.create(method).refund()`, and customer refund notification.
