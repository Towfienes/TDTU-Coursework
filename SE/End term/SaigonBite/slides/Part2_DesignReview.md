# Presentation 2 — Design Review (9 minutes)

Course requirement: a 7–10 minute walkthrough of the CRC cards, the database logic and the Figma
prototype. Every member speaks and answers at least one individual question about their own use case.

Target: **9 minutes** with one minute of buffer. Ten slides, three speakers.

## Slide plan

| # | Slide | Speaker | Time |
|---|---|---|---|
| 1 | Title, team, the four blocks | 524H0195 | 0:00–0:25 |
| 2 | Design at a glance — five numbers, three decisions | 524H0195 | 0:25–0:50 |
| 3 | Use case diagram with actor generalisation | 524H0179 | 0:50–2:05 |
| 4 | Order state machine — eight states, eight transitions | 524H0195 | 2:05–3:30 |
| 5 | CRC cards — responsibilities before attributes | 524H0191 | 3:30–4:30 |
| 6 | Payments as a Strategy — the Week 5 change | 524H0195 | 4:30–5:45 |
| 7 | Database logic — one schema for two customer types | 524H0191 | 5:45–6:40 |
| 8 | Architecture and NFR1–NFR6 | 524H0195 | 6:40–7:30 |
| 9 | Prototype walkthrough and the Figma link | 524H0179 | 7:30–8:45 |
| 10 | Change-request readiness, close | 524H0195 | 8:45–9:00 |

## Script (English, projected; speak from these notes, do not read)

### 1 — Opening (25 s, 524H0195)

"Good morning. This is the design that turns our forty-seven functional requirements and six quality attributes into a working
structure. I am Tiến; with me are Thành and Phú. We will walk the structure, the behaviour, the
architecture and the prototype, and each of us will answer for his own use case."

### 2 — Design at a glance (25 s, 524H0195)

"Five numbers set the scope: forty-seven functional requirements and six quality attributes, six primary use cases, eight order states, twelve
entities and seventeen design figures. Three decisions carry the weight — generalised actors, a state
machine, and a payment Strategy. Thành takes the structure."

### 3 — Actors (75 s, 524H0179)

Point at the diagram.

"One abstract Customer, two concrete types. The reason this is a design decision and not a drawing is
that the two types differ in three places: how they register, which payment methods they may choose,
and what a delivery address looks like. A Local Customer gives a mobile number; a Tourist gives a
passport, a nationality and an email, and may give a hotel and room.

We kept one Users table with a discriminator and one profile table per type. The alternative — two
separate customer tables — would make the revenue report a union of two queries and would break the
moment an admin searches for a customer without knowing which kind they are."

### 4 — Order lifecycle (85 s, 524H0195)

"Eight states. Three are terminal. The table on the right is the whole contract: from each state, which
state, by which actor, under which guard.

Two guards matter. Record cancellation reasons where BR16 requires them. Before a cash order becomes Delivered, the assigned shipper must confirm cash collection. Business-layer services enforce these guards together with the legal state transitions.

The important claim is where it is enforced. A transition is refused by the service layer and written
to the application log as a refused attempt. The interface never decides."

### 5 — CRC cards (60 s, 524H0191)

"The CRC cards identify — responsibilities and collaborators, no attributes. The card for
`PricingEngine` lists exactly two things: calculate the total from a snapshot, and return the reasons a
calculation is not allowed. No card mentions a database.

`OrderStateMachine` answers one question — can this actor move this order from here to there — for
exactly the eight legal pairs. That is the whole class. Writing the cards first is why the class diagram
follows the same responsibilities: the responsibilities are explicit."

### 6 — Payments as a Strategy (75 s, 524H0195)

"BR13 is not a validation rule; it is a family of behaviours with a per-actor visibility rule. A switch
inside `OrderService` would put five gateway calls, the actor matrix and the cash ceiling in one method.
A subclass per customer type would duplicate the whole flow to vary one list of three methods.

The Strategy isolates the varying part. One interface, five implementations, one resolver. The order
service asks the resolver for the strategy matching the method; it never names a concrete gateway. The
actor rule lives in `IsAvailableFor`, next to the method it constrains. That single decision is why the
Week 5 change request costs one class and one registration line instead of a branch inside an existing
class."

### 7 — Database logic (55 s, 524H0191)

"Two points about the schema. The final total is whole VND; discounts and raw total remain decimal until one final half-up rounding.

And nothing referenced by an order is hard-deleted. Hubs, brands, menu items and users carry an
inactive flag, and the order line stores the item name and unit price it was sold at. If a menu item is
removed next month, a delivered order from last month still renders correctly and the revenue report
still adds up."

### 8 — Architecture (50 s, 524H0195)

"Three tiers, and the dependency arrow points one way. The pricing engine and the state machine depend
on nothing above them and on no framework. That is not purity for its own sake: it is what let us write
rule tests that need no database, web server or browser; actual execution evidence belongs to Part 3. Every NFR is pinned to a mechanism and to a test we will run in Part 3; NFR2 is the one to
remember — one class, one registration line, zero edits."

### 9 — Prototype (75 s, 524H0179)

"Four stages: sketch, wireframe, visual, interactive. Five screens matter for this review — the hub and
menu browse, the checkout with the full price breakdown, the payment step, the order tracking screen
with the eight real states, and the two reports.

The checkout screen is the one to look at. It shows every component of BR10 separately, in the order
the rule specifies, ending in one rounded total. If the breakdown and the total ever disagree, the
design is wrong, not the arithmetic. Payment changes its method set with the signed-in customer type.
The grid holds from 390 to 1440 pixels. The native Figma file now has four stage pages and six flows. The link is in section 2.6.5 of the cumulative report; public Present access still needs a final check."

### 10 — Change request (15 s, 524H0195)

"We expect the change request in Week 5 to be a new payment method. It is one class and one registration
line, and the pull request will count added against modified files. Thank you — questions on any use
case, and its owner will answer."

## Anticipated questions

| Question | Answer |
|---|---|
| Why not put the cash confirmation inside the state machine? | The machine models order state; cash confirmation is an order-level fact that gates one transition. Putting money in the machine would make every other transition carry a field it never uses |
| Why one Users table instead of two? | Reports and admin search span both types; two tables would force a union and a discriminator-by-table anyway |
| What if a hub has capacity zero? | Rejected at creation by a check constraint; load would be a division by zero, which the specification does not define |
| Where would a new pricing rule go? | One step in the pricing engine plus its boundary pair. No controller, view, entity or migration changes |
| Why store the item name on the order line? | So a delivered order is reproducible after the menu changes; the same reason the price snapshot exists |
| Which requirement is hardest to test? | BR17, because it needs a sequence — place, change the world, edit — rather than a single call |


Figma supplied by the team: https://www.figma.com/design/Bj7alLGP1ERLUqii2f7pUW/Untitled?node-id=11-615
Four native stage pages and saved interactions were checked separately. Live Present/public access remains unverified because automated browsers were rejected. Open the Figma file in the owner account before presenting.
