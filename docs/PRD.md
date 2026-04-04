# Adaptive ERP Platform PRD

## Document Status
- Version: 0.1
- Date: 2026-03-20
- Status: Draft

## Product Summary
Adaptive ERP Platform is an ERP system built on ERPNext/Frappe and extended with a MiroFish-inspired intelligence connector. ERPNext remains the system of record for transactions and approvals. The intelligence layer builds enterprise memory, explains business state, recommends actions, runs simulations, and powers an office assistant for daily operations.

## Vision
Create a business operating platform that combines trustworthy ERP execution with explainable intelligence, controlled automation, and conversational access to operational and financial data.

## Problem Statement
Traditional ERP systems are strong at recording transactions but weak at explaining status, adapting to company-specific patterns, and supporting staff through natural language. Generic AI assistants are strong at language but weak at using authoritative ERP data, respecting permissions, and producing auditable actions. This product combines both approaches.

## Goals
- Provide a reliable ERP backbone for finance, inventory, logistics, procurement, sales, and operations.
- Automate routine work such as invoicing, AR follow-up, dispatch planning, and exception handling.
- Explain why a recommendation or automation is appropriate for a specific company.
- Learn from company data, outcomes, and user requests.
- Support text-first office assistant behavior now and voice-assisted interaction later.

## Non-Goals
- Full autonomous accounting without human approval.
- Uncontrolled self-modifying ERP logic in production.
- A generic chatbot disconnected from business systems.
- Replacing ERPNext transaction logic with agent logic.

## Primary Users
- Finance
- Accounts receivable and accounts payable
- Dispatch and logistics
- Warehouse and operations
- Procurement
- Sales and customer support
- Executives and office staff

## Core Use Cases
- Ask where an invoice is, why it is delayed, and what is blocking it.
- Ask where a truck is, what route it is on, and whether it is late.
- Auto-generate recurring or event-driven invoice drafts.
- Prioritize AP and AR work based on risk and expected impact.
- Generate route recommendations and delay alerts.
- Produce daily office briefings and operational summaries.
- Draft follow-up actions, reminders, and tasks.

## Functional Requirements
### ERP Core
- Use ERPNext as source of truth for transactional data and workflows.
- Support standard modules for accounting, stock, sales, purchasing, delivery, and manufacturing.

### Assistant
- Support natural-language questions over ERP and connected operational data.
- Return status, reasons, blockers, and next-step suggestions.
- Enforce role-based visibility and permissions.
- Log assistant interactions for audit and improvement.

### Automation
- Support suggest, draft, and controlled auto-execute modes.
- Automate recurring invoicing and invoice-on-delivery draft generation.
- Automate AR reminders and AP prioritization.
- Automate route alerts, task assignment, and exception routing.

### Intelligence
- Build enterprise memory from ERP records, documents, comments, and user instructions.
- Maintain a knowledge graph of entities and relationships.
- Generate recommendations with rationale and confidence.
- Support simulation and what-if analysis for routes, payment timing, and workflow choices.
- Learn from accept, reject, edit, and outcome signals.

### Governance
- Policy-based automation boundaries.
- Approval thresholds for high-risk actions.
- Action and recommendation audit trail.
- Explainability for every material recommendation.

## Non-Functional Requirements
- High reliability for ERP execution.
- Near-real-time status for operational lookups where telemetry exists.
- Full traceability for assistant answers and automated actions.
- Secure role-based data filtering.
- Modular services that can scale independently.
- Observability across ERP, automation, and intelligence layers.

## User Stories
- As a finance user, I want to ask where an invoice is and why it is delayed.
- As a dispatcher, I want to know where a truck is and whether a delay will impact customer commitments.
- As an AR clerk, I want the system to draft the best next follow-up based on payment behavior.
- As an AP clerk, I want the invoice queue sorted by match confidence and urgency.
- As an executive, I want a daily summary of financial and operational exceptions.
- As an office worker, I want to ask the system business questions in plain language and get grounded answers.

## Success Metrics
- Invoice cycle time
- Days sales outstanding
- AP processing time
- On-time delivery rate
- Route ETA accuracy
- Recommendation acceptance rate
- Assistant answer accuracy
- Exception resolution time
- Manual hours saved by automation
- User override rate

## Release Strategy
### MVP
- ERPNext foundation
- Adaptive custom app
- Assistant for invoice and truck status
- Blocker explanation
- Recurring invoice drafts
- AR reminder drafts
- Delivery trip recommendations
- Recommendation logging and feedback capture

### Phase 2
- Enterprise memory and retrieval
- Operational alerts and daily summaries
- AP prioritization
- Cash and close support

### Phase 3
- Simulation engine
- Policy-driven controlled autonomy
- Voice-enabled office assistant

## Risks
- Incorrect assistant answers can damage trust.
- Over-aggressive automation can create financial or operational errors.
- Low-quality master data will reduce recommendation quality.
- Stale telemetry can make truck or route answers misleading.

## Risk Mitigations
- Retrieval-ground all answers.
- Require source references in assistant and recommendation responses.
- Roll out automation in draft-first mode.
- Keep ERPNext as system of record.
- Add freshness indicators to time-sensitive answers.
