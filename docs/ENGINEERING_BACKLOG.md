# Adaptive ERP Platform Engineering Backlog

## Epic 1: Repo and Platform Foundation
### Story 1.1
Create the monorepo structure for ERP app, services, infra, schemas, and docs.

### Story 1.2
Define shared environment configuration and service naming conventions.

### Story 1.3
Create developer runbooks for local setup and service startup order.

## Epic 2: Frappe App Scaffold
### Story 2.1
Create `adaptive_erp` app scaffold.

### Story 2.2
Add DocTypes for recommendations, policy, feedback, and alerts.

### Story 2.3
Add whitelisted endpoints for assistant and recommendation access.

### Story 2.4
Add dashboards and list views for recommendation review.

## Epic 3: Event Backbone
### Story 3.1
Define outbox document schema and publishing hooks.

### Story 3.2
Hook Sales Invoice submit/update events into outbox.

### Story 3.3
Hook Delivery Trip and Delivery Note updates into outbox.

### Story 3.4
Hook Payment Entry and Task updates into outbox.

### Story 3.5
Build event worker with idempotent processing.

### Story 3.6
Add dead-letter handling and replay support.

## Epic 4: Assistant MVP
### Story 4.1
Implement assistant gateway service.

### Story 4.2
Implement invoice status retrieval flow.

### Story 4.3
Implement invoice blocker explanation flow.

### Story 4.4
Implement truck and trip status retrieval flow.

### Story 4.5
Log assistant queries and sources used.

### Story 4.6
Enforce role-based access on assistant responses.

## Epic 5: Automation MVP
### Story 5.1
Implement recurring invoice draft generation.

### Story 5.2
Implement invoice-on-delivery draft generation.

### Story 5.3
Implement AR reminder draft generation.

### Story 5.4
Implement delivery delay alert creation.

### Story 5.5
Implement task creation for manual follow-up.

## Epic 6: Recommendation and Policy Engine
### Story 6.1
Implement policy evaluation service.

### Story 6.2
Implement recommendation document lifecycle.

### Story 6.3
Implement recommendation review and approval UI.

### Story 6.4
Implement recommendation outcome recording.

## Epic 7: Intelligence Core
### Story 7.1
Ingest selected ERP documents into enterprise memory.

### Story 7.2
Implement vector retrieval for invoices, trips, and linked documents.

### Story 7.3
Implement minimal knowledge graph links across customer, invoice, order, trip, and payment entities.

### Story 7.4
Generate recommendation rationale from retrieved context.

### Story 7.5
Record user feedback signals from approve, reject, and edit actions.

## Epic 8: External Integrations
### Story 8.1
Define GPS ingestion contract.

### Story 8.2
Build first telemetry adapter for truck location.

### Story 8.3
Add document/OCR ingestion contract for invoice attachments.

### Story 8.4
Add map and ETA enrichment interface.

## Epic 9: Observability and Safety
### Story 9.1
Implement audit logging for assistant, recommendations, and automation actions.

### Story 9.2
Implement metrics for assistant accuracy proxies and automation acceptance.

### Story 9.3
Add freshness checks for time-sensitive answers.

### Story 9.4
Add policy guardrails for forbidden actions.

## Epic 10: Pilot Readiness
### Story 10.1
Create pilot configuration for first company/site.

### Story 10.2
Prepare seeded demo data and test scenarios.

### Story 10.3
Define support runbook for incorrect answers or bad recommendations.

### Story 10.4
Define go-live checklist and rollback plan.
