# Dispatcher Workflow

## Purpose
Document the minimum manual truck-visibility workflow for the Areda pilot before telematics is added.

## Pilot Roles
- `dispatcher@areda.local`: operational dispatcher for trip and truck visibility
- `ar@areda.local`: accounts receivable clerk for invoice and payment follow-up
- `exec@areda.local`: read-oriented pilot executive

All pilot users are company-scoped to `Areda Pilot LLC`.

## Dispatcher Steps
1. Sign in as `dispatcher@areda.local`.
2. Open the `Delivery Trip` for the active route.
3. Confirm the linked `Delivery Note`, vehicle, and customer stop are correct.
4. Create or update a `Trip Status Update`.
5. Set `status`, `location_text`, `next_stop`, `eta`, and `delay_reason` when applicable.
6. Save the update so the assistant can answer live truck-status questions from ERP data.

## AR Clerk Steps
1. Sign in as `ar@areda.local`.
2. Review `Sales Invoice` records and related `Payment Entry` links.
3. Use the assistant to ask invoice status or blocker questions.
4. Review draft AR policy behavior through `Automation Policy`.

## Executive Steps
1. Sign in as `exec@areda.local`.
2. Review `Assistant Query Log`, `Trip Status Update`, and `Automation Policy`.
3. Validate that answers and operating records match the real pilot flow.

## Current Pilot Password
All three seeded pilot users currently use the value of `PHASE1_USER_PASSWORD`.
The default bootstrap value is `AredaPilot!2026` unless you override it in the environment before seeding.

## Later Note
Once the essential systems and features are complete, add a single run-server script so the full platform can be started and demonstrated from one command.
