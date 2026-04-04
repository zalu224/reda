# Adaptive ERP Platform Implementation Blueprint

## Goal
Translate the product architecture into a build sequence that produces a working adaptive ERP with controlled autonomy.

## Assumptions
- Single implementation workspace for now.
- ERPNext/Frappe is the transactional base.
- Initial rollout is a single-company internal pilot.
- Each future customer or company will get its own intelligence boundary for memory, policy, and assistant context.
- Assistant starts as text-first inside the ERP experience.
- Automation starts in suggest and draft modes before broader autonomy.
- Truck status in MVP is ERP-driven first, with telematics integration added after provider and hardware selection.

## Build Principles
- Start with event correctness before advanced intelligence.
- Start with grounded retrieval before simulation.
- Start with draft automation before auto-execution.
- Build auditability and policy controls before autonomy expansion.

## Workstream A: Platform Foundation
### Objective
Establish the repo layout, service boundaries, and ERP extension points.

### Deliverables
- root project structure
- `adaptive_erp` app scaffold
- service scaffolds
- environment and config conventions
- initial local runbook

## Workstream B: ERP App Foundation
### Objective
Implement the custom Frappe app that anchors policy, recommendations, and assistant access.

### First Build Items
- DocTypes
- hooks
- whitelisted APIs
- dashboards
- admin settings
- recommendation review views

### Required MVP DocTypes
- Business Objective
- Automation Policy
- Approval Boundary
- Recommendation
- Recommendation Outcome
- Feedback Signal
- Operational Alert
- Assistant Query Log
- External Signal

## Workstream C: Event Backbone
### Objective
Capture ERP and external changes as normalized events.

### First Build Items
- ERP outbox model
- hook handlers for:
  - Sales Invoice
  - Delivery Note
  - Delivery Trip
  - Payment Entry
  - Task
- event worker
- retry and dead-letter behavior

### Exit Criteria
- business events are persisted, replayable, and idempotent
- recommendation and assistant consumers can rely on them

## Workstream D: Assistant MVP
### Objective
Ship a useful operational assistant before broader autonomy.

### First Queries
- where is invoice X
- why is invoice X delayed
- where is truck Y
- what is blocking delivery Z

### Capabilities
- intent classification
- entity resolution
- permission-aware retrieval
- grounded answer formatting
- source linking
- query logging

### Exit Criteria
- users get direct, source-backed answers
- users can trust the assistant for operational lookup

## Workstream E: Automation MVP
### Objective
Automate safe, repetitive work in draft-first mode.

### First Automations
- recurring invoice drafts
- invoice-on-delivery drafts
- AR reminder drafts
- delivery delay alerts
- follow-up task creation

### Policy Rules
- low-risk administrative actions may draft automatically
- sensitive financial actions must stop at approval

## Workstream F: Intelligence Core
### Objective
Add memory and recommendation capability without breaking ERP control.

### First Build Items
- enterprise memory ingestion scoped to the pilot company
- selected document and record embeddings
- minimal graph links between invoices, orders, trips, customers, and payments
- recommendation generation with rationale
- feedback ingestion

### Exit Criteria
- recommendations are company-aware
- recommendations include reason and expected impact

## Workstream G: Simulation
### Objective
Add controlled what-if capability for decisions, not live mutation.

### First Scenarios
- invoice timing and follow-up timing
- route prioritization tradeoff
- delivery delay impact

### Simulation Rules
- run against snapshots
- expose assumptions
- show forecast vs actual over time

## Workstream H: Controlled Autonomy
### Objective
Move selected automations from draft to auto-execute after evidence.

### Candidate Actions
- reminder email sends
- delay alerts
- close checklist tasks
- recurring invoice drafts moving to submit only in well-bounded cases later

### Readiness Conditions
- stable accuracy
- low override rate
- clear rollback path
- explicit policy approval

## 12-Week Plan
### Weeks 1-2
- finalize repo structure
- scaffold app and services
- define environment variables
- encode custom DocTypes
- define event contracts in code

### Weeks 3-4
- implement ERP hooks
- implement outbox
- build event worker
- seed recommendation and policy models

### Weeks 5-6
- build assistant query endpoint
- implement invoice lookup and blocker explanation
- add assistant query logging

### Weeks 7-8
- integrate delivery and truck lookup
- add freshness handling for external telemetry
- add delivery alert workflow

### Weeks 9-10
- implement recurring and invoice-on-delivery drafts
- implement AR reminder drafts
- build recommendation review UI

### Weeks 11-12
- add memory ingestion and retrieval
- add first recommendation scoring
- add feedback capture and metrics

## Definition of Done for MVP
- assistant answers invoice and truck questions correctly with sources
- ERP events are normalized and consumable
- recommendation records exist with rationale and policy outcome
- at least two draft automations are running in pilot scope
- audit trail exists for assistant queries, recommendations, and actions

## Future Multi-Company Shape
- each company gets a dedicated intelligence namespace
- memory, retrieval indexes, policies, and recommendation history remain company-scoped
- cross-company sharing is forbidden by default
