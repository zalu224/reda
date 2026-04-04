# Adaptive ERP Platform Architecture

## Overview
The platform combines ERPNext/Frappe, a custom Frappe app, a MiroFish-inspired intelligence service, an automation engine, and a conversational assistant layer.

## Architectural Principles
- ERPNext is the authoritative system of record.
- Intelligence influences actions but does not bypass controls.
- Automation is policy-gated.
- Assistant responses must be grounded in source systems.
- Simulation is isolated from live transactional state.
- Human override is always available.

## High-Level Architecture
```mermaid
flowchart TD
    U["Users"] --> UX["Web UI / Mobile / Chat / Voice"]
    UX --> AG["Assistant Gateway"]

    AG --> ERP["ERPNext / Frappe"]
    AG --> INTEL["Intelligence Service"]
    AG --> AUTO["Automation Engine"]
    AG --> POLICY["Policy Layer"]

    ERP --> OUTBOX["Event Outbox"]
    ERP --> DB["ERP Data"]

    OUTBOX --> WORKER["Event Worker"]
    DB --> INTEL
    WORKER --> INTEL
    WORKER --> AUTO

    EXT["GPS / Maps / OCR / Email / Banking / Carrier APIs"] --> INTEG["Integration Service"]
    INTEG --> WORKER
    INTEG --> INTEL

    INTEL --> MEM["Memory / Vector Store"]
    INTEL --> GRAPH["Knowledge Graph"]
    INTEL --> SIM["Simulation Engine"]
    INTEL --> REC["Recommendation Engine"]

    REC --> AUTO
    POLICY --> AUTO
    AUTO --> ERP

    ERP --> OBS["Logs / Metrics / Outcomes"]
    AUTO --> OBS
    INTEL --> OBS
```

## Main Components
### ERP Core
- ERPNext standard modules
- Frappe permissions, workflows, scheduler, notifications
- custom DocTypes via `adaptive_erp`

### Custom Frappe App
- DocTypes for policies, recommendations, and feedback
- event hooks
- whitelisted APIs
- recommendation review UI
- assistant access endpoints

### Event Worker
- reads ERP outbox
- normalizes events
- publishes to downstream consumers
- handles retries and dead-letter behavior

### Integration Service
- ingests external signals such as GPS, OCR, email, and banking events
- maps them into normalized domain events

### Intelligence Service
- memory ingestion
- retrieval
- graph updates
- recommendation generation
- explanation generation
- simulation
- feedback calibration

### Automation Engine
- executes low-risk or approved actions
- creates draft records
- creates tasks, notifications, and escalations
- logs action outcomes

### Assistant Gateway
- receives user query
- resolves identity and permissions
- orchestrates retrieval and reasoning
- returns grounded answer or action result

## Runtime Layers
### Synchronous Paths
- assistant question answering
- recommendation review and approval
- immediate ERP UI actions

### Asynchronous Paths
- event processing
- model enrichment
- recommendation generation
- daily briefings
- telemetry ingestion
- simulation jobs

## Data Boundaries
- ERP database stores transactional records and custom DocTypes.
- Event store retains normalized change events.
- Vector store retains document and record embeddings.
- Graph store retains entity relationships.
- Object store retains documents, attachments, reports, and transcripts.
- Metrics store retains KPIs and recommendation outcomes.

## Trust and Control Model
- Source of truth: ERPNext and connected source systems
- Source of reasoning: intelligence service
- Source of execution permission: policy layer
- Source of user-visible audit: ERP custom DocTypes and observability stack

## Automation Tiers
- Suggest
- Draft
- Auto-Execute
- Forbidden

## Sensitive Action Boundaries
- No autonomous GL postings.
- No autonomous tax-sensitive changes.
- No autonomous high-value disbursements.
- No silent master-data mutation.

## Deployment Notes
- Keep ERP and intelligence services independently deployable.
- Use queue-backed background workers.
- Prefer stateless service APIs with explicit stores.
- Plan for multi-company data separation from the start.
