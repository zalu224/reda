# Adaptive ERP Platform Domain Model

## Overview
The platform domain model extends ERPNext entities with intelligence, automation, feedback, and assistant-specific concepts.

## Core Domain Areas
- Commercial operations
- Finance operations
- Logistics and delivery
- Procurement and inventory
- Manufacturing and execution
- Intelligence and policy
- Assistant interactions

## ERP-Centered Entities
### Commercial
- Customer
- Contact
- Address
- Item
- Price List
- Quotation
- Sales Order
- Delivery Note
- Sales Invoice
- Payment Entry

### Procurement
- Supplier
- Purchase Order
- Purchase Receipt
- Purchase Invoice

### Inventory and Warehousing
- Warehouse
- Batch
- Serial Number
- Stock Entry

### Logistics
- Vehicle
- Driver
- Delivery Trip
- Route Stop

### Finance
- Journal Entry
- Payment Entry
- GL Entry
- Cost Center
- Account

### Operations
- Task
- Issue
- Project
- Work Order

## Adaptive Platform Entities
### Business Objective
Represents strategic priorities or temporary optimization goals.

Fields:
- objective_name
- company
- priority
- description
- effective_from
- effective_to
- target_metrics

### Automation Policy
Defines how automation behaves for a domain or action.

Fields:
- policy_name
- domain
- action_type
- mode
- confidence_threshold
- amount_threshold
- approval_required
- active

### Approval Boundary
Represents rule-based escalation boundaries.

Fields:
- boundary_name
- domain
- condition_type
- threshold_value
- approver_role
- active

### Recommendation
Represents a proposed action or guidance item.

Fields:
- recommendation_type
- target_doctype
- target_name
- rationale
- confidence
- expected_impact
- policy_decision
- status
- created_from_event
- model_version

### Recommendation Outcome
Represents what happened after the recommendation.

Fields:
- recommendation
- human_decision
- executed
- actual_outcome
- measured_at
- variance_vs_expected

### Feedback Signal
Captures user feedback or system-observed learning signal.

Fields:
- signal_type
- source_type
- source_ref
- user
- value
- notes
- timestamp

### Simulation Scenario
Represents a reusable what-if definition.

Fields:
- scenario_name
- domain
- description
- target_entities
- kpi_set
- assumptions

### Simulation Run
Represents execution of a scenario against a snapshot.

Fields:
- scenario
- snapshot_id
- started_at
- completed_at
- result_summary
- recommendation_link

### External Signal
Represents non-ERP operational updates.

Fields:
- signal_source
- signal_type
- entity_type
- entity_id
- payload
- event_time
- freshness_seconds

### Operational Alert
Represents a user-facing proactive alert.

Fields:
- alert_type
- severity
- target_role
- related_doctype
- related_name
- reason
- recommended_action
- status

### Assistant Query Log
Represents a user interaction with the assistant.

Fields:
- user
- channel
- query_text
- intent
- entities_resolved
- sources_used
- response_summary
- confidence
- action_taken
- created_at

### Knowledge Source
Represents external or internal documents used for enterprise memory.

Fields:
- source_type
- title
- uri
- entity_links
- access_scope
- last_ingested_at

## Relationship Highlights
- Customer has many Sales Orders, Sales Invoices, and Payment Entries.
- Sales Invoice may depend on Delivery Note and Sales Order.
- Delivery Trip includes Route Stops and is linked to Vehicle and Driver.
- Recommendation targets a business record and is governed by an Automation Policy.
- Recommendation Outcome closes the learning loop for a Recommendation.
- Feedback Signal may point to Recommendation, Assistant Query Log, or ERP documents.
- External Signal may update Delivery Trip, Vehicle, or Payment state.
- Business Objective modifies how recommendations are prioritized.

## Assistant Domain View
Assistant answers rely on resolving:
- entity references from natural language
- user role and permissions
- latest status from ERP and external signals
- cross-record blockers and dependencies
- available actions allowed by policy
