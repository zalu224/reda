# Truck Telematics Recommendation

## Goal
Add truck location and trip freshness to the platform without overbuilding hardware and integrations for the pilot phase.

## Recommendation Summary
Start with a staged approach:

### Stage 1: Pilot Without Hardware Lock-In
- use ERP delivery trips and manual status updates first
- allow dispatcher-entered location, last contact, and delay reason fields
- design the integration contract before buying hardware

### Stage 2: Entry Telematics Rollout
- equip pilot trucks with cellular GPS trackers or a fleet platform that exposes an API
- ingest location pings into `integration-service`
- attach latest signal to `Delivery Trip`, `Vehicle`, and `External Signal`

### Stage 3: Full Operational Enrichment
- add ETA provider
- add geofencing, arrival detection, and freshness monitoring
- use this data for route alerts and assistant answers

## Hardware Options
### Best Pilot Path
- hardwired or OBD-II/LTE GPS tracker per vehicle
- cellular connectivity included with device or SIM-backed plan
- optional driver mobile app as backup when hardware is offline

### Hardware Selection Criteria
- stable API access
- ping interval configurability
- cellular coverage quality in operating region
- installation simplicity
- power-loss recovery
- tamper resistance
- per-device operating cost

## Software Requirements
- provider API or webhook support
- unique device-to-vehicle mapping
- timestamped location pings
- speed, heading, ignition state if available
- optional geofence or stop detection

## Recommended Platform Pattern
- `integration-service` pulls or receives provider updates
- updates normalized to `gps.location_received`
- `event-worker` links signals to `Vehicle` and `Delivery Trip`
- ERP stores current operational state
- assistant answers include freshness and source

## MVP Data Contract
Each truck location signal should include:
- provider
- device_id
- vehicle_id
- latitude
- longitude
- received_at
- speed_kmh if available
- heading if available
- ignition_state if available

## Business Rules
- if location is older than threshold, assistant must say data is stale
- if no live telemetry exists, assistant should fall back to ERP trip status and manual update notes
- route and ETA automation should remain suggest-only until telemetry quality is proven

## Recommendation for Your Pilot
Because no telematics source exists yet, do not block the pilot on hardware procurement.

Use this order:
1. build truck status assistant against ERP delivery trip records and manual update notes
2. finalize normalized telemetry contract in code
3. select tracker vendor after confirming truck count, geography, and installation model
4. integrate live location once the assistant and event backbone already work
