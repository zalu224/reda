# Adaptive ERP Platform DocType Catalog

## Purpose
This document defines the recommended custom Frappe DocTypes for the single-company pilot and notes which ones should be built first.

## MVP DocTypes

### Outbox Event
System event record used to persist normalized business events before downstream processing.

Key fields:
- event_type
- source_system
- entity_doctype
- entity_name
- company
- occurred_at
- payload_json
- processing_status
- retry_count

### Automation Policy
Stores per-domain automation behavior and approval boundaries.

Key fields:
- policy_name
- domain
- action_type
- mode
- confidence_threshold
- amount_threshold
- approval_role
- active

### Recommendation
Stores a proposed action, rationale, and policy decision.

Key fields:
- recommendation_type
- target_doctype
- target_name
- company
- rationale
- confidence
- policy_mode
- policy_reason
- status

### Assistant Query Log
Stores user queries, resolved intent, sources, and response summary.

Key fields:
- company
- channel
- query_text
- intent
- entities_json
- sources_json
- response_summary
- confidence

### External Signal
Stores normalized non-ERP signals such as GPS, OCR, or carrier updates.

Key fields:
- company
- signal_source
- signal_type
- entity_type
- entity_id
- event_time
- freshness_seconds
- payload_json

### Trip Status Update
Stores manual truck and trip updates until live telematics are integrated.

Key fields:
- company
- vehicle_id
- delivery_trip
- status
- location_text
- next_stop
- eta
- delay_reason
- update_source
- notes
- event_time

### Feedback Signal
Stores accept, reject, edit, and outcome feedback from users or workflows.

Key fields:
- company
- signal_type
- source_doctype
- source_name
- signal_value
- notes
- captured_at

### Operational Alert
Stores proactive alerts for dispatch, finance, or exception workflows.

Key fields:
- company
- alert_type
- severity
- related_doctype
- related_name
- reason
- recommended_action
- status

## Near-Term DocTypes

### Business Objective
Stores optimization goals such as cash preservation, delivery performance, or margin focus.

### Approval Boundary
Stores domain-specific escalation rules.

### Recommendation Outcome
Stores post-decision results and actual measured impact.

## Design Notes
- All intelligence-facing DocTypes should be company-scoped.
- All JSON-rich fields should be treated as transport structures, not final analytics models.
- `Trip Status Update` is intentionally included for the pilot because truck status starts with ERP/manual updates before telematics.
