# Adaptive ERP Platform Automation Policy Model

## Purpose
This document defines how the platform decides whether a recommended action should be suggested, drafted, auto-executed, or blocked.

## Policy Principles
- Finance-sensitive actions require stronger controls than informational actions.
- The same action type may have different policies by company, domain, or risk tier.
- Confidence alone is not enough; business rules also apply.
- Every policy decision must be auditable.

## Automation Modes
### Suggest
- show recommendation only
- no system mutation

### Draft
- create a draft document, task, or communication
- human reviews before submission

### Auto-Execute
- execute automatically when policy conditions are satisfied
- record action trace and outcome

### Forbidden
- never allow automation for this action type without redesign

## Policy Inputs
- action type
- business domain
- company
- document type and value
- confidence score
- exception flags
- customer or vendor risk class
- user role
- business objective
- regulatory or tax flags
- operational freshness indicators

## Example Policy Matrix

| Domain | Action | Default Mode | Notes |
| --- | --- | --- | --- |
| Invoicing | Recurring invoice creation | Draft | Auto-execute later only for clean recurring contracts |
| Invoicing | Reminder email | Auto-Execute | Only below configured risk thresholds |
| AR | Follow-up task creation | Draft | Safe but should remain visible |
| AP | Payment proposal batch | Draft | Never pay automatically in MVP |
| Logistics | Delay alert notification | Auto-Execute | Requires fresh telemetry |
| Logistics | Route resequencing suggestion | Suggest | Human dispatch approval first |
| Finance | Journal entry creation | Forbidden | Human-controlled only |
| Finance | Close task creation | Auto-Execute | Low-risk administrative work |

## Policy Evaluation Flow
1. Recommendation or action request is created.
2. Policy engine gathers context.
3. Hard-stop rules are checked.
4. Confidence and threshold rules are checked.
5. Approval boundary rules are checked.
6. Final mode is assigned.
7. Result is logged to policy decision trail.

## Hard-Stop Rules
- No autonomous GL postings.
- No autonomous tax-sensitive document mutation.
- No autonomous high-value payment release.
- No autonomous vendor master changes.
- No autonomous customer credit override.

## Approval Boundary Examples
- invoice amount over threshold
- customer in dispute state
- vendor flagged as high risk
- route touches safety-sensitive region
- stale telemetry for location-based actions
- missing source document for financial automation

## Policy Decision Record
Each evaluated action should record:
- policy version
- inputs used
- matched rules
- final mode
- approving actor if any
- timestamp
- linked recommendation or action record

## Governance Workflow
- Product and domain owners define target policies.
- Platform team encodes deterministic rules.
- Pilot teams review false positives and false negatives.
- Policies are updated in versioned form, not silently replaced.
