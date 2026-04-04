# Adaptive ERP Platform MVP Roadmap

## Goal
Deliver a working first release that proves three things:
- ERPNext can remain the trusted transaction backbone.
- MiroFish-inspired intelligence can explain and improve operations.
- The assistant and automation layers produce measurable operational value.

## MVP Scope
- ERPNext base setup
- `adaptive_erp` custom app
- assistant for invoice and truck status
- explanation of blockers and delays
- recurring invoice drafts
- AR reminder drafts
- delivery trip recommendations
- recommendation logging and feedback capture
- policy-gated automation modes

## Out of Scope for MVP
- full voice assistant
- autonomous finance execution
- deep manufacturing simulation
- broad external connector coverage beyond immediate needs

## Phase 0: Discovery
### Deliverables
- process map
- source system list
- KPI baseline
- risk and approval assumptions
- target domain prioritization

## Phase 1: ERP and App Foundation
### Deliverables
- ERPNext environment
- custom app scaffold
- custom DocTypes
- event outbox
- logging and audit basics

## Phase 2: Assistant MVP
### Deliverables
- assistant query endpoint
- invoice status lookup
- truck status lookup
- blocker explanation flow
- assistant query logging

## Phase 3: Automation MVP
### Deliverables
- recurring invoice draft flow
- invoice-on-delivery draft flow
- AR reminder draft flow
- delivery exception alert flow
- recommendation review screen

## Phase 4: Intelligence MVP
### Deliverables
- enterprise memory for selected records
- retrieval layer
- initial knowledge graph links
- recommendation rationale
- user feedback capture

## Exit Criteria
- Users can ask where an invoice is and get a grounded answer.
- Users can ask where a truck is and get a fresh status or freshness warning.
- Invoice draft automation works for selected scenarios.
- Recommendation records include rationale and policy decision.
- Feedback signals are stored and visible.

## Suggested Timeline
- Weeks 1-2: discovery and data mapping
- Weeks 3-5: ERP/app foundation
- Weeks 6-8: assistant MVP
- Weeks 9-10: automation MVP
- Weeks 11-12: intelligence MVP hardening

## KPI Targets for MVP
- 20% reduction in time to answer invoice status questions
- 25% reduction in manual AR follow-up preparation time
- measurable reduction in manual dispatch lookups
- recommendation acceptance rate above 50% in pilot domains
