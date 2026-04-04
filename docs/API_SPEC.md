# Adaptive ERP Platform API Spec

## Overview
This document defines the initial service APIs for assistant queries, recommendations, simulations, and event ingestion.

## API Style
- JSON over HTTPS
- explicit versioning
- bearer-token or session-based auth depending on channel
- role-based authorization enforced on every request

## Authentication
- ERP UI requests may use authenticated Frappe session context.
- External or service requests should use signed service tokens.
- Assistant and action APIs must enforce user identity and permission context.

## 1. Assistant APIs
### `POST /api/v1/assistant/query`
Submit a natural-language query.

Request:
```json
{
  "query": "Where is invoice INV-2026-00412?",
  "channel": "web",
  "context": {
    "company": "Example Co"
  }
}
```

Response:
```json
{
  "answer": "Invoice INV-2026-00412 is submitted and unpaid.",
  "reason": "The invoice has been issued, but no linked payment entry has been posted.",
  "sources": [
    {"doctype": "Sales Invoice", "name": "INV-2026-00412"}
  ],
  "next_actions": [
    "Create follow-up task"
  ],
  "confidence": 0.95,
  "query_log_id": "AQL-0001"
}
```

### `POST /api/v1/assistant/action`
Request an action from the assistant.

Request:
```json
{
  "intent": "create_follow_up_task",
  "target": {
    "doctype": "Sales Invoice",
    "name": "INV-2026-00412"
  },
  "parameters": {
    "assignee": "accounts_receivable@example.com"
  }
}
```

Response:
```json
{
  "status": "draft_created",
  "action_reference": {
    "doctype": "Task",
    "name": "TASK-00045"
  }
}
```

## 2. Recommendation APIs
### `POST /api/v1/recommendations/evaluate`
Trigger recommendation evaluation for a target entity or domain.

### `GET /api/v1/recommendations/{id}`
Fetch a recommendation and its rationale.

### `POST /api/v1/recommendations/{id}/approve`
Approve a recommendation.

### `POST /api/v1/recommendations/{id}/reject`
Reject a recommendation with optional reason.

### `POST /api/v1/recommendations/{id}/feedback`
Provide structured feedback.

Feedback request:
```json
{
  "feedback_type": "edited_before_approval",
  "value": "Changed follow-up timing from 3 days to 5 days"
}
```

## 3. Simulation APIs
### `POST /api/v1/simulations/run`
Run a named scenario.

Request:
```json
{
  "scenario_name": "route_delay_tradeoff",
  "domain": "logistics",
  "target_entities": [
    {"doctype": "Delivery Trip", "name": "TRIP-2026-00091"}
  ],
  "parameters": {
    "optimization_goal": "on_time_delivery"
  }
}
```

### `GET /api/v1/simulations/{id}`
Fetch simulation output and KPIs.

## 4. Event APIs
### `POST /api/v1/events/ingest`
Ingest normalized events from ERP or integration services.

### `POST /api/v1/external-signals/ingest`
Ingest non-ERP telemetry or provider updates.

## 5. Health and Observability APIs
### `GET /api/v1/health`
Basic health endpoint.

### `GET /api/v1/readiness`
Dependency readiness endpoint.

## Error Contract
```json
{
  "error": {
    "code": "permission_denied",
    "message": "User is not allowed to perform this action."
  }
}
```

## Authorization Notes
- Assistant answers must only include records visible to the caller.
- Action endpoints must enforce approval and policy checks.
- Service-to-service APIs should use scoped credentials.
