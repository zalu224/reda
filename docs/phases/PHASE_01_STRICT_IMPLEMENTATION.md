# Phase 1: Strict Implementation

## Status
- Created: 2026-03-22
- Last Edited: 2026-03-23
- Finished On: TBD
- State: Active

## Goal
Get one company running on a tailored ERP baseline with real invoice and delivery workflows, real user roles, event capture, and enough operational visibility for the assistant layer to read from it.

## Phase 1 Rule
No learning layer, no autonomous behavior, and no simulation work until this phase is complete.

## Required Outcome
By the end of Phase 1:
- one pilot company can operate inside ERPNext
- invoices and delivery/trip workflows work end to end
- truck status can be recorded manually
- the custom Adaptive ERP DocTypes exist
- events are captured into the outbox
- the assistant can be wired against real ERP data next

## Progress Snapshot
Completed so far:
- WSL2 Ubuntu confirmed as the supported local runtime
- Bench initialized successfully
- `erpnext` installed on `pilot.localhost`
- `adaptive_erp` installed on `pilot.localhost`
- Adaptive ERP DocTypes are present in the site database
- pilot company `Areda Pilot LLC` created through ERPNext setup
- pilot customer and service item seeded for invoice validation
- manual `Trip Status Update` record created for vehicle `17`
- submitted invoice `ACC-SINV-2026-00001` created in the live site
- `Outbox Event` is created on invoice submit
- assistant retrieval works against live ERP data for invoice and truck status
- local demo launch scripts exist for frontend-only and frontend-plus-backend runs
- stock item receipt, submitted `Delivery Note`, and submitted `Delivery Trip` are live in the pilot site
- manual truck status is linked to real trip `MAT-DT-2026-00001`
- `delivery_note.submitted` and `delivery_trip.updated` events are present in the outbox
- linked sales invoice `ACC-SINV-2026-00002` is created from `MAT-DN-2026-00001`
- assistant invoice retrieval now resolves a live delivery-backed invoice instead of only the original standalone seed

Still required before Phase 1 can be considered done:
- invoice and delivery workflow tailoring
- role and permission tailoring beyond `Administrator`
- documented dispatcher workflow for manual truck updates in the pilot company

## Strict Order of Execution

### Step 1: Install and Run ERPNext Locally
Deliverables:
- working local ERPNext instance
- pilot company created
- admin access confirmed
- baseline modules enabled
- supported local runtime selected: WSL2 Ubuntu

Exit criteria:
- users can log in
- ERP loads without setup blockers
- company exists in system
- install path does not depend on native Windows Bench

### Step 2: Configure Pilot Company Core Data
Deliverables:
- company profile
- customers
- items
- taxes and currency
- users and roles
- warehouses
- trucks or delivery vehicles

Exit criteria:
- a pilot invoice can be created against valid master data
- delivery and trip records can be linked to real entities

### Step 3: Tailor ERP Workflow to Company Reality
Deliverables:
- invoice statuses mapped to business process
- delivery/trip workflow mapped to business process
- approval rules configured
- custom fields added where standard ERPNext is insufficient

Exit criteria:
- invoice creation, submission, and blocker handling match the pilot company workflow
- delivery status tracking matches the real operation

### Step 4: Create Adaptive ERP MVP DocTypes
Required DocTypes:
- Outbox Event
- Automation Policy
- Recommendation
- Assistant Query Log
- External Signal
- Trip Status Update
- Feedback Signal
- Operational Alert

Exit criteria:
- DocTypes are installed and visible in Frappe
- records can be created manually for testing

### Step 5: Wire ERP Hooks and Outbox
Deliverables:
- hooks enabled for Sales Invoice, Delivery Note, Delivery Trip, Payment Entry, and Task
- events inserted into Outbox Event
- payloads are readable and consistent

Exit criteria:
- submitting or updating target records creates outbox entries
- event structure matches the normalized schema

### Step 6: Enable Manual Truck Visibility
Deliverables:
- Trip Status Update form usable by staff
- link from trip update to Delivery Trip and vehicle identifier
- manual update workflow documented for dispatch

Exit criteria:
- staff can record where a truck is
- assistant will have a valid operational source before telematics exists

### Step 7: Validate Real Business Flow
Run these end-to-end tests:
- create customer and item
- create sales order
- create delivery note
- create trip or delivery record
- add manual truck status update
- create invoice
- submit invoice
- capture outbox event

Exit criteria:
- the entire transaction chain works without manual database edits
- the source records needed for assistant answers exist

### Step 8: Prepare Assistant Integration Surface
Deliverables:
- assistant query endpoint ready
- mapping defined for:
  - invoice status
  - invoice blocker reason
  - truck status
  - trip status freshness

Exit criteria:
- assistant can be connected to live ERP retrieval in Phase 2 without redesigning the data model

## Required Tests
- invoice submit creates outbox event
- delivery trip update creates outbox event
- Trip Status Update can be created in the live site
- delivery note submit creates outbox event
- user permissions block unauthorized access
- sample invoice and truck lookup data exists

## Hard Stops
- do not add recommendation learning yet
- do not add autonomous actions yet
- do not add voice yet
- do not add telematics hardware dependency yet

## Definition of Done
- pilot company can run real invoice and delivery operations
- custom DocTypes exist and are usable
- outbox is working
- truck status can be recorded manually
- the ERP is tailored enough that assistant queries will be meaningful

## What Comes Immediately After
Proceed to Phase 2 only after invoice and delivery status answers can be derived from real ERP records.
