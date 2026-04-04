# Adaptive ERP Platform Event Schema

## Purpose
This document defines the normalized event contract used between ERPNext, integration services, the intelligence service, and automation workers.

## Design Goals
- Preserve business meaning from ERP and external systems.
- Make downstream processing deterministic.
- Support traceability, retries, and replay.
- Support cross-service correlation.

## Event Categories
- ERP document lifecycle events
- workflow events
- external telemetry events
- assistant action events
- recommendation events
- automation execution events
- simulation events

## Canonical Event Envelope
```json
{
  "event_id": "uuid",
  "event_type": "sales_invoice.submitted",
  "event_version": 1,
  "source": "erpnext",
  "company": "Example Co",
  "site": "default-site",
  "occurred_at": "2026-03-20T10:15:00Z",
  "recorded_at": "2026-03-20T10:15:02Z",
  "actor": {
    "type": "user",
    "id": "user@example.com"
  },
  "entity": {
    "doctype": "Sales Invoice",
    "name": "INV-2026-00412"
  },
  "correlation_id": "uuid",
  "trace_id": "uuid",
  "payload": {},
  "related_entities": [],
  "metadata": {}
}
```

## Required Envelope Fields
- `event_id`
- `event_type`
- `event_version`
- `source`
- `occurred_at`
- `entity`
- `payload`

## ERP Event Types
### Transactional
- `sales_order.created`
- `sales_order.submitted`
- `sales_invoice.created`
- `sales_invoice.submitted`
- `sales_invoice.cancelled`
- `purchase_invoice.created`
- `purchase_invoice.submitted`
- `payment_entry.submitted`
- `delivery_note.submitted`
- `delivery_trip.updated`
- `stock_entry.submitted`
- `work_order.updated`

### Workflow
- `workflow.approved`
- `workflow.rejected`
- `workflow.escalated`
- `assignment.created`
- `assignment.completed`

### Automation
- `automation.recommendation_created`
- `automation.draft_created`
- `automation.action_executed`
- `automation.action_failed`

### Assistant
- `assistant.query_received`
- `assistant.response_sent`
- `assistant.action_requested`
- `assistant.action_completed`

### Intelligence
- `recommendation.generated`
- `recommendation.approved`
- `recommendation.rejected`
- `feedback.recorded`
- `simulation.started`
- `simulation.completed`

### External Signals
- `gps.location_received`
- `ocr.invoice_extracted`
- `carrier.status_updated`
- `banking.payment_status_updated`
- `email.message_received`

## ERP Payload Guidance
ERP-origin payloads should include:
- record status before and after if relevant
- important numeric values
- currency and company context
- approval and workflow markers
- document links

Example:
```json
{
  "status_before": "Draft",
  "status_after": "Submitted",
  "grand_total": 10550.25,
  "currency": "USD",
  "customer": "Acme Corp",
  "posting_date": "2026-03-20",
  "linked_documents": [
    {"doctype": "Sales Order", "name": "SO-2026-00118"},
    {"doctype": "Delivery Note", "name": "DN-2026-00291"}
  ]
}
```

## External Signal Payload Guidance
External signal payloads should include:
- provider identifier
- external entity reference
- freshness or timestamp data
- raw payload reference if stored elsewhere

Example GPS payload:
```json
{
  "vehicle_id": "TRUCK-17",
  "latitude": 34.0522,
  "longitude": -118.2437,
  "speed_kmh": 61,
  "heading": 274,
  "received_at": "2026-03-20T10:12:00Z",
  "trip_id": "TRIP-2026-00091"
}
```

## Idempotency and Replay
- `event_id` must be globally unique.
- Consumers must support idempotent processing.
- Replay must not create duplicate recommendations or actions.
- Failed events should move to a dead-letter path with diagnostic metadata.

## Correlation Rules
- Use `correlation_id` to tie together related events from one business flow.
- Use `trace_id` for request-scoped observability across services.

## Storage Guidance
- Persist raw events before downstream processing.
- Store normalized records separately from raw source payloads.
- Keep audit retention policy aligned with finance and operations requirements.
