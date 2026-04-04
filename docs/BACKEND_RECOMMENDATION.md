# Backend Recommendation

## Recommendation
Use a split local backend:

- **ERP core:** ERPNext / Frappe
- **Assistant and intelligence APIs:** FastAPI

## Why
ERPNext/Frappe should remain the transaction engine and workflow source of truth. FastAPI should power the local assistant, intelligence, simulation, and integration services.

## Rationale
- Frappe already provides document models, permissions, workflows, and REST/RPC access.
- FastAPI provides a fast local API layer with typed request models, async support, and built-in OpenAPI docs.
- This keeps ERP logic stable while letting the adaptive layer evolve independently.

## Local Deployment Shape
- ERPNext/Frappe on the local network
- FastAPI services on the same machine or the central AI machine
- local model runtime, vector store, and graph store beside the FastAPI services

## Recommendation for This Project
- Keep `adaptive_erp` inside Frappe for DocTypes, hooks, and persistence.
- Use FastAPI for:
  - assistant gateway
  - intelligence service
  - integration service adapters
  - simulation APIs later

## Sources
- [Frappe REST API](https://docs.frappe.io/framework/v13/user/en/guides/integration/rest_api)
- [FastAPI official docs](https://fastapi.tiangolo.com/)
