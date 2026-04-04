# event-worker

This service processes normalized events from ERPNext and external integrations.

## Responsibilities
- consume ERP outbox events
- normalize records into canonical event schema
- publish to downstream consumers
- ensure idempotent handling
- support retry and dead-letter flows

## MVP Focus
- Sales Invoice
- Delivery Note
- Delivery Trip
- Payment Entry
- Task
