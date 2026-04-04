# integration-service

This service ingests external operational signals and converts them into normalized events or enrichment data.

## Planned Integrations
- GPS / telematics
- map and ETA provider
- OCR and document extraction
- email ingestion
- banking and payment status

## MVP Focus
- first truck location source
- manual or lightweight document ingestion support

## Current Recommendation
- start with manual `Trip Status Update` records inside ERP
- normalize those updates through the integration contract now
- add hardware telematics only after provider and vehicle rollout decisions are final
