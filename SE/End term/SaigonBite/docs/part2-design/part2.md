# Part 2: Software Design, Architecture & UI/UX (20 marks)

This chapter extends the Part 1 baseline: 47 functional requirements, six quality attributes and assumptions A1–A5. The main use cases remain D (Ngô Lâm Tiến, 524H0195), A (Nguyễn Công Thành, 524H0191) and B (Nguyễn Trọng Phú, 524H0179). The designs below are contracts for Part 3; planned safeguards and tests are not execution evidence.

## 2.1 Overall Use Case Diagram

![Figure 2.1.1: System boundary, Customer generalisation and use cases A–F, payments and reports](diagrams/use-case-overall.svg)

Customer is abstract; Local Customer and Foreign Tourist inherit ordering and tracking. Their identity validation and permitted payment methods differ (BR13, BR18). Browsing is public; checkout requires authentication. Authorisation is enforced by the server (FR-S2), including direct requests that bypass the UI.

| Actor | Interactions and constraints |
|---|---|
| Customer (abstract) | Register, browse a hub, build a cart, obtain a breakdown, pay, track, edit while Placed and cancel while Placed/Confirmed. |
| Local Customer | Ten-digit Vietnamese mobile and simulated OTP; MoMo, VNPay or COD. |
| Foreign Tourist | Passport, nationality and email with simulated verification; Apple Pay, PayPal or COD; usable address with optional hotel/room. |
| Kitchen Staff | Confirm, prepare and mark Ready at the staff member's hub; reject Placed with a reason. |
| Shipper | Pick up an assigned Ready order, deliver, confirm COD collection or record failed delivery. |
| System Admin | Maintain brands/menu, hubs, vouchers and accounts; assign shippers, cancel Confirmed orders, set rain flag, view R1/R2/dashboard. |

| Use case | Requirement set | Owner |
|---|---|---|
| A — Manage Menu & Brands | FR-A1–FR-A6; BR12 | Thành 524H0191 |
| B — Manage Hubs & Capacity | FR-B1–FR-B5; BR8 | Phú 524H0179 |
| C — Manage Vouchers | FR-C1–FR-C3; BR9 | Tiến 524H0195 |
| D — Place and Manage Orders | FR-D1–FR-D14; BR1–BR12, BR15–BR17 | Tiến 524H0195 |
| E — Manage User Accounts | FR-E1–FR-E4; BR18 | Thành 524H0191 |
| F — Manage Deliveries | FR-F1–FR-F4; BR14–BR16 | Phú 524H0179 |
| Payment services included by D | FR-P1–FR-P4; BR13–BR14 | Tiến 524H0195 |
| R1 / R2 and dashboard | FR-R1 / FR-R2, FR-S3 | Thành / Phú |

The include relationships express required pricing and payment selection in checkout. They do not imply that an asynchronous online payment is already successful when an order is created. The rain flag is a platform-wide Admin operation, independent of editing one hub (FR-S4).

## 2.2 Use Case Specifications

### 2.2.1 Use Case 1: Place and Manage Orders (author: 524H0195)

| Item | Content |
|---|---|
| Name / ID | UC-D — Place and Manage Orders; owner Ngô Lâm Tiến. |
| Actors | Customer; payment provider for online methods; kitchen/shipper later consume the order. |
| Related FR / BR | FR-D1–FR-D14, FR-P1–FR-P4, FR-S2/FR-S5; BR1–BR17. |
| Preconditions | Authenticated Customer; selected active hub; cart of 1–30 available lines, 1–20 per line, all brands operated by the same hub; usable address. |
| Trigger | Customer requests checkout and confirms the displayed breakdown/method. |
| Main flow | 1. Validate ownership, cart membership, availability and quantities. 2. Snapshot Vietnam placement timestamp, exact hub load and rain flag. 3. Validate at most one voucher and compute S, Q, V, F, D, R, R2, raw and final Total in BR10 order. 4. Refuse BR1/BR2/BR8/BR12 failures; otherwise show the full breakdown. 5. Offer only actor-permitted methods and enforce COD ceiling. 6. Persist the Placed order, line/unit-price snapshots and initial history atomically. 7. Record each payment attempt; COD stays awaiting collection, a simulated method is labelled simulated, and VNPay remains Pending until its authenticated callback confirms success. 8. Show order number, breakdown and tracking. |
| Alternate flows | Invalid voucher: show refusal and V=0 breakdown, then require confirmation before placing (A4). Placed edit: reuse timestamp/load/rain; retain existing line prices, use validated current prices only for newly added items (A5). Cancellation in Placed/Confirmed: retain order/history and simulate a full online refund (BR16). Payment failure: retain the saved unpaid order and failed attempt for explicit retry. |
| Exception flows | Subtotal below 50,000, distance above 8 km, load at least 90%, wrong-hub/unavailable items or invalid quantities: refuse before payment. Unauthorised actor: reject on server. Stale edit after status change: refuse without overwriting. Invalid/mismatched/replayed callback: no additional financial effect; see 2.4.4. |
| Success postconditions | One Placed order and its immutable placement/line snapshots; initial null→Placed history; payment attempts tied to the order, each with actor/time/method/outcome. Preparation requires an eligible payment outcome. |
| Failure postconditions | Validation failure leaves the cart intact and creates no order. A later payment failure leaves the existing order unpaid with a failed attempt, never a fabricated paid state. |
| Part 3 acceptance examples | Worked example: S=200,000, load 20%, 3.2 km, 15:00, dry, no voucher → Total=205,000. Boundaries 49,999/50,000; 8/8.01 km; 29.5/30% and 89.5/90%; COD 1,000,000/1,001,000. |

### 2.2.2 Use Case 2: Manage Menu & Brands (author: 524H0191)

| Item | Content |
|---|---|
| Name / ID | UC-A — Manage Menu & Brands; owner Nguyễn Công Thành. |
| Actors | Admin for writes; any visitor for read-only hub/category browsing. |
| Related FR / BR | FR-A1–FR-A6, FR-S2; BR12; NFR4/NFR5. |
| Preconditions | Writes require authenticated Admin. At least one active operating hub is selected when a brand is created. |
| Trigger | Admin chooses Create, Edit, Availability or Delete in the catalogue. |
| Main flow | 1. Authorise the write. 2. Load brands/menu and operating hubs. 3. Create a brand with name/description/hubs, or a menu item with name/category/positive whole-VND price/brand/availability. 4. Read and filter by hub/category. 5. Edit the selected record or toggle availability. 6. Validate inputs and persist the change. 7. On delete, set IsDeleted; retain referenced rows and order-line snapshots. Refresh the catalogue. |
| Alternate flows | Removing one hub-brand association removes that association only. Making an item unavailable retains its catalogue identity but blocks add-to-cart and checkout. Deleting an item used by a delivered order leaves that order and historical R1 amounts unchanged. |
| Exception flows | Non-Admin write: refuse. Missing name/hub, non-positive price, unknown brand or malformed values: field-level validation, no write. Concurrent change: re-read and require confirmation rather than silently overwrite; implementation evidence is due in Part 3. |
| Success postconditions | Valid catalogue update visible; order history and historical reports preserved. |
| Failure postconditions | Previous catalogue record remains; no partial brand/hub association write. |
| Part 3 acceptance examples | Create→read→edit→soft-delete; direct non-Admin POST refused; unavailable and wrong-hub items rejected; historical order name/unit price and R1 unchanged after catalogue edit/delete. |

### 2.2.3 Use Case 3: Manage Hubs & Capacity (author: 524H0179)

| Item | Content |
|---|---|
| Name / ID | UC-B — Manage Hubs & Capacity; owner Nguyễn Trọng Phú. |
| Actors | Admin; customers and staff consume the resulting capacity/admission decision. |
| Related FR / BR | FR-B1–FR-B5, FR-R2, FR-S2; BR8/BR17. |
| Preconditions | Authenticated Admin for writes; kitchen capacity is a positive whole number. |
| Trigger | Admin opens the hub list and chooses Create, Edit or Delete. |
| Main flow | 1. Authorise Admin. 2. Read district/address/capacity and derived load. 3. Create a hub with valid district/address/positive integer capacity. 4. Edit hub details or capacity. 5. Compute load = 100 × count(Confirmed or Preparing at hub) / capacity, excluding the prospective order. 6. Show updated load; new orders at load ≥90% are refused and offered another hub. 7. Delete by IsDeleted=true, retaining historical orders and report references. |
| Alternate flows | Lowering capacity may raise load above 90%; existing orders continue with their stored snapshots while new orders are refused. Warn before removing the last operating hub of a brand. R2 reads the same load definition as order admission. |
| Exception flows | Zero, negative or fractional capacity; missing address; unauthorised update; stale concurrent edit: refuse without a partial write. A deleted hub cannot receive new orders. |
| Success postconditions | Valid hub create/update/soft-delete; current load recomputed, no repricing of existing orders. |
| Failure postconditions | Previous hub/capacity retained; no division by zero or rounded-down admission decision. |
| Part 3 acceptance examples | Full CRUD with retained history; capacity boundary 0/1; 59/200=29.5% earns Quiet Kitchen, 179/200=89.5% accepts, 180/200=90% refuses; R2 agrees with admission. |

Secondary scopes retain Part 1 ownership: Tiến maintains vouchers; Thành handles both registration variants and account administration; Phú handles shipper assignment, COD confirmation and failed delivery. R1 belongs to Thành and R2 to Phú. All member names above describe responsibility, not proof of completed peer review.

## 2.3 Behavioral Diagrams

### 2.3.1 Sequence Diagram for Use Case 1 (author: 524H0195)

![Figure 2.3.1: UC-D placement collaboration, frozen price inputs and transactional initial history](diagrams/uc-D-sequence.svg)

The sequence fixes pricing before payment and snapshots before recalculation. The diagram is the synchronous placement view; live VNPay settlement is the asynchronous extension in 2.4.4. External gateway requests must not hold a database transaction open. The initial order/history write is atomic; each callback commits its payment result atomically. Invalid pricing performs no gateway call.

### 2.3.2 Activity Diagram for Use Case 2 (author: 524H0191)

![Figure 2.3.2: UC-A Admin operations, validation and historical-data-preserving soft delete](diagrams/uc-A-activity.svg)

The Admin/system lanes distinguish input from validation. Both first-time and historically referenced items use soft delete. Availability is separate from deletion, and the server re-checks availability and hub-brand membership at checkout (BR12).

### 2.3.3 Activity Diagram for Use Case 3 (author: 524H0179)

![Figure 2.3.3: UC-B capacity validation, derived load and the 90 percent admission guard](diagrams/uc-B-activity.svg)

Hub capacity is positive and integral. Load remains a derived decimal percentage; it must not be truncated before comparing with 30% or 90%. A capacity update affects new admission, not stored prices of existing orders (BR8/BR17).

### 2.3.4 Order State Diagram (team)

![Figure 2.3.4: Eight order states with authorised transitions, COD guard and terminal outcomes](diagrams/order-state.svg)

| From → To | Authorised actor | Required condition |
|---|---|---|
| Placed → Confirmed | Kitchen Staff | Staff belongs to order hub; online payment eligibility checked before preparation. |
| Placed → Cancelled | Customer / Kitchen Staff | Customer owns order; kitchen rejection requires reason. |
| Confirmed → Preparing | Kitchen Staff | Staff belongs to order hub. |
| Confirmed → Cancelled | Customer / Admin | Customer owns order; online-paid cancellation is refunded in full (simulated). |
| Preparing → Ready | Kitchen Staff | Staff belongs to order hub. |
| Ready → OutForDelivery | Assigned Shipper | Shipper assignment recorded by Admin, with assignment time (A1). |
| OutForDelivery → Delivered | Assigned Shipper | COD requires cash-collected confirmation first (BR14). |
| OutForDelivery → Failed | Assigned Shipper | Unreachable customer, recorded reason; settlement follows A2. |

Delivered, Cancelled and Failed are terminal. The business layer checks the state/actor/conditions, then writes state and one OrderStatusHistory row in the same transaction. A rejected request changes no state/history; an operational refusal log is separate from transition history. Part 3 must reject at least five forbidden cases: Placed→Preparing, Placed→Ready, Ready→Delivered, Delivered→Cancelled and Preparing→Cancelled; it must also reject wrong actors and uncollected COD delivery.

## 2.4 Structural & CRC Design

### 2.4.1 CRC Cards

| Class | Responsibilities | Collaborators |
|---|---|---|
| Order | Aggregate lines, status, price/condition snapshots, shipper and payment association; retain historical identity. | OrderLine, User, Hub, PaymentRecord, OrderStatusHistory |
| OrderLine | Store item name/unit price and quantity; retain original values after catalogue edits. | Order, MenuItem |
| User / profiles | Shared identity, hashed password, role and nullable customer discriminator; subtype validation. | LocalCustomerProfile, TouristProfile, Order |
| Hub / HubBrand | Positive capacity, operating brands and soft delete; derive current load from order states. | Brand, Order, HubLoadService |
| Brand / MenuItem | Catalogue attributes, price, availability and historical-data-safe delete. | HubBrand, OrderLine |
| Voucher | Validity, active flag, type/value/cap/minimum; expose terms without computing order totals. | PricingService, VoucherRequest |
| PricingEngine | Pure BR1–BR12 calculation; preserve fractional values; single final half-up rounding. | PriceContext, PriceResult |
| OrderStateMachine | Allowed state/actor pairs and terminal checks; no persistence. | OrderService, OrderStatus, ActorRole |
| IPaymentStrategy | Method-specific availability and charge initiation; distinguish Pending/Success/Failure. | PaymentRequest, PaymentResult |
| PaymentStrategyResolver | Resolve one registered method and filter by customer type. | IPaymentStrategy implementations, DI |
| OrderService | Orchestrate validation, snapshot, pricing, payment attempts and atomic transitions. | PricingService, HubLoadService, state machine, resolver, DbContext |
| Payment callback handler | Authenticate callback, validate order/amount and commit outcome once. | VNPay adapter, PaymentRecord, Order, DbContext |
| ReportService | Authorised R1/R2 projections shared by charts and tables. | Orders, lines, hubs and history |

The CRC table is the authoritative readable card set. The following overview shows the six central collaborations; it complements the table rather than replacing individual responsibilities.

![Figure 2.4.1: Overview of the six central CRC collaborations](diagrams/crc-overview.svg)

### 2.4.2 UML Class Diagram / ERD

![Figure 2.4.2: Baseline entity relationships, pricing domain and payment Strategy](diagrams/class-diagram.svg)

The diagram summarises entity names and relationships; the following tables give the precision, assignment-time and callback constraints. Identity/customer specialisation uses one User schema, not disconnected local/tourist databases.

| Relationship | Multiplicity / invariant |
|---|---|
| User → profiles | User has zero/one LocalCustomerProfile or TouristProfile, consistent with CustomerType; staff/admin have neither. |
| Hub ↔ Brand | Many-to-many through HubBrand; each join references existing records. |
| Brand → MenuItem | One-to-many; each menu item belongs to one brand. |
| Customer / Hub → Order | One-to-many; each order has one owning customer and one selected hub. |
| Order → OrderLine | One-to-many, 1–30 lines at placement; quantities 1–20. |
| Order → history / payments | One-to-many, append-only histories and payment attempts; retain failed attempts. |
| Resolver → IPaymentStrategy | Holds registered implementations; services depend on interface, not method-specific branches. |

![Figure 2.4.3: Payment Strategy realisations, customer-method policy and asynchronous VNPay settlement](diagrams/payment-strategy.svg)

Five payment strategies implement the same contract: MomoStrategy, VnPayStrategy, ApplePayStrategy, PayPalStrategy and CodStrategy. Local permits MoMo/VNPay/COD; Tourist permits ApplePay/PayPal/COD. COD re-checks Total≤1,000,000 on the server. Adding a method means one implementation plus registration, with no edits to existing payment classes (NFR2).

### 2.4.3 Database Design Notes

| Area | Design and reason |
|---|---|
| Shared customer schema | Users carries unique identifier, password hash, role, nullable CustomerType and IsDeleted; subtype profiles use UserId as PK/FK. Validate BR18 before insert; database uniqueness prevents duplicate registrations. |
| Money precision | UnitPrice, final Total and payment Amount are whole VND. Intermediate Q, V, F and raw total use decimal precision; do not truncate to long. Example from Part 1: 61,111−6,111.1−5,499.99+15,000=64,499.91 → 64,000, not 65,000. |
| Snapshot precision | Persist Vietnam timestamp, exact placement load and rain flag. Existing line prices remain unchanged; new lines use validated current prices on a Placed edit (A5). Retain applied voucher terms or an immutable voucher snapshot. |
| Soft delete | Users, hubs, brands and menu items referenced by orders remain stored with IsDeleted. Voucher deactivation uses IsActive. HubBrand removal may remove the join only; orders preserve the relevant name/price snapshot. |
| Protected history | No application delete operation for orders/lines/history/payment attempts. History contains actor/time/from/to/reason; payment attempts contain actor/time/method/amount/outcome. Assignment stores AssignedShipperId and AssignedAt (FR-F1/A1). |
| Concurrency | Validate current status and ownership inside the write transaction. Use a concurrency token/conditional update and a unique provider reference to prevent stale overwrites and duplicate settlement. These require Part 3 tests. |

Part 1 assumptions retain their meanings: A1 manual Admin shipper assignment; A2 full simulated refund after Failed online delivery and no COD collection; A3 usable address with optional hotel/room; A4 invalid-voucher review/confirmation; A5 old/new catalogue unit-price treatment on a Placed edit. None is instructor approval.

### 2.4.4 VNPay Sandbox and Callback Design

FR-P4 requires a complete live sandbox path. A successful HTTP response serving checkout is Pending, not proof of payment. Credentials stay outside source control.

| Stage | Design contract |
|---|---|
| Initiate | Validate Local customer/order ownership, persist pending attempt, generate signed merchant/order/amount request with reachable return and callback URLs. |
| Browser return | Display Pending/confirmed outcome from stored server data; do not trust a browser-provided success flag. |
| Authenticate callback | Verify signature, merchant, provider reference, matching order and exact amount before changing paid state. |
| Commit once | In one transaction persist authenticated outcome and provider transaction ID. A unique provider reference/event and conditional state update make repeats idempotent. |
| Failure / cancellation | Retain unsuccessful attempt and unpaid order for explicit retry; no online preparation before an eligible payment outcome. |
| Part 3 evidence | Redacted live success and failure/cancellation; tests for invalid signature, wrong amount/order, duplicate callback and retries. No sandbox execution is claimed here. |

## 2.5 Architecture & Quality Design

![Figure 2.5.1: MVC presentation, business/domain decisions and EF Core data tier](diagrams/architecture.svg)

| Layer | Components and boundary |
|---|---|
| Presentation | Controllers, Razor Views and ViewModels; Bootstrap 5; EN/VI resources; Chart.js. Translate requests and display outcomes; no duplicate pricing formula or state table. |
| Business / application | OrderService, PricingService, HubLoadService, AccountService, ReportService and payment orchestration. Authorise, validate, query and coordinate transactions. |
| Domain | Pure PricingEngine and OrderStateMachine; payment interfaces/resolver and method policies. Pricing/state decisions depend on neither HTTP nor EF. External gateway I/O is isolated behind the Strategy adapter. |
| Data | SaigonBiteDbContext, EF Core Code-First configurations/migrations, SQL Server baseline. SQLite is a labelled local/test fallback, not SQL Server verification. |

| Principle | Application and requirement |
|---|---|
| Separation of concerns | Pricing computes; state machine decides transitions; orchestration persists; Views present. One authoritative rule implementation (NFR6). |
| High cohesion / low coupling | Immutable price input/result types; services collaborate through narrow interfaces rather than sharing controller/session state. |
| Single responsibility | Pricing, lifecycle, registration, reporting and each gateway have separate reasons to change. |
| Open/closed / substitution | A new Strategy supplies the declared result contract, including refusal/pending, without changing existing methods (NFR2). |
| Interface segregation / dependency inversion | Clients request strategy/resolver contracts; gateway details do not leak into checkout or reports. |
| Pricing location BR1–BR14 | BR1–BR12 in PricingEngine; BR13 method eligibility and BR14 COD ceiling in payment policy/Strategy, COD collection guard in OrderService. No fee calculation in controllers/entities. |

| NFR | Planned design verification in Part 3 |
|---|---|
| NFR1 Performance | Time one 30-line calculation against the Part 1 <1.5 s target; report measured environment/results, not a guessed duration. |
| NFR2 Maintainability | Demonstrate an added payment Strategy and registration with zero edits to existing payment classes; retain actual diff. |
| NFR3 Usability | EN/VI session preference; usable grids at 390/768/1440 px; inspect DOM overflow, forms, focus and actual interactions. |
| NFR4 Security | ASP.NET Core Identity password hash; server role/ownership policies; one refusal test per role; authenticated payment callbacks. |
| NFR5 Auditability | Compare successful status writes to retained history rows; retain payment actor/time/outcome on every attempt; no application edit/delete path. |
| NFR6 Reliability | Invalid transitions refused, snapshot-price repeatability, stale edit rejection and duplicate-callback idempotency. |

FR-S3 dashboard controls include date range and hub selection. Authorised server projections supply the chart and table together, so changing a filter cannot leave them on different datasets. R1 excludes Cancelled/Failed; R2 uses Confirmed/Preparing load and history-derived Confirmed→Ready duration. Planned tests change both filters, compare totals and attempt the same endpoints as non-Admin roles.

## 2.6 UI/UX Design

### 2.6.1 Required Screens and User Journey

![Figure 2.6.1: Required screens and four-stage UI design progression](diagrams/ui-screen-map.svg)

| Screen | Purpose and requirements |
|---|---|
| Hub / menu | Select active hub and browse its brands/categories; unavailable items marked; prohibit wrong-hub cart lines (FR-A2/FR-A5/FR-A6, BR12). |
| Cart / checkout | Quantity validation and all BR10 components before payment; visible BR1/BR2/BR8 refusal; A4 requires approval after invalid-voucher repricing (FR-D1–FR-D11). |
| Payment | Local: MoMo/VNPay/COD; Tourist: ApplePay/PayPal/COD. COD unavailable above rounded 1,000,000; pending/failure/success distinct (FR-P1–FR-P4). |
| Tracking / role console | Eight states, timestamps and permitted actions; Kitchen Staff advances own hub; Admin assigns; assigned Shipper confirms cash/delivery/failure (FR-F1–FR-F4). |
| R1 Revenue | Date range, category and method summaries, exclusions stated; chart/table from same data (FR-R1). |
| R2 Utilization / dashboard | Orders, average preparation time, load and Quiet Kitchen count per hub; date/hub controls (FR-R2, FR-S3). |

### 2.6.2 Key Screen Evidence

The following captures show the standalone HTML visual/interaction reference. Its sample data illustrate the interface; they are not live financial results or evidence of a completed Figma file. The text tables above remain the readable specification at print size.

![Figure 2.6.2: Checkout with itemised BR10 price components and final total](screens/04-checkout.png)

![Figure 2.6.3: Actor-specific payment choices and COD rule](screens/05-payment.png)

![Figure 2.6.4: Revenue report visual reference with category and payment summaries](screens/07-revenue.png)

![Figure 2.6.5: Hub utilization visual reference with per-hub load and preparation metrics](screens/08-utilization.png)

![Figure 2.6.6: Mobile menu at 390 px](screens/_mobile-390-menu.png)

![Figure 2.6.7: Order tracking with role controls and status history](screens/06-track.png)

![Figure 2.6.8: Hub selection and brand browsing](screens/01-hubs.png)

### 2.6.3 Four-Stage Figma Progression

| Stage | Required artefact and review |
|---|---|
| 01 Sketch | Rough screen structure and journey alternatives; retain original layout decisions without claiming a meeting that did not occur. |
| 02 Wireframe | Greyscale frames and clear primary actions; ordering, tracking and both reports; include empty/error and mobile states. |
| 03 Visual | Consistent jade/terracotta palette, typography, spacing, named components and labelled status colours. Reference PNGs support this stage but do not demonstrate editable components by themselves. |
| 04 Prototype | Connect hub→menu→cart→checkout→payment→tracking; provide Local/Tourist payment variants and Admin/kitchen/shipper paths; connect R1/R2/dashboard. Test Start flow and Back/navigation links. |

The native Figma file must preserve the four stages and working navigation. The HTML reference helps validate behaviour but does not substitute for the required Figma deliverable.

### 2.6.4 Responsive Layout and Accessibility

Desktop 1440 px uses a three-column menu and side-by-side report panels; tablet 768 px uses two menu columns and stacked report panels; mobile 390 px uses one column and full-width actions. Tables may scroll inside a labelled container, but the page and primary controls must not overflow. Bootstrap-compatible grid behaviour is the application target; the HTML reference implements its own CSS grid.

Keep EN/VI labels consistent; the application uses resources and session-persistent preference, while the HTML reference uses its own dictionary. Monetary amounts retain fractional intermediates where necessary and show the final payable whole-VND total. Status includes text as well as colour. Inputs have labels; keyboard focus remains visible; destructive actions require confirmation and rejection reasons where BR16 demands them. Accessibility targets need interaction verification, not just screenshots.

### 2.6.5 Public Figma Link and Review Status

Figma file supplied by the team: https://www.figma.com/design/Bj7alLGP1ERLUqii2f7pUW/Untitled?node-id=11-615

On 6 November, the native file was populated with four separate stage pages, editable Auto Layout/components, 89 prototype frames including three flow initialisers, and six starting flows. Saved reactions passed 634 state/navigation assertions for pricing, payment eligibility, delivery guards and filters. Layouts were inspected at 390/768/1440 px. Anonymous Present access remains unverified: browser requests returned 403/404. The scenarios use illustrative data; live payment integration belongs to Part 3. All three members must still rehearse the live design demonstration.
