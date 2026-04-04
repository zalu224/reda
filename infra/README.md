# Infrastructure

This directory is reserved for deployment and environment assets.

## Suggested Contents
- local development compose files
- container definitions
- infrastructure as code
- environment-specific configuration templates
- observability stack config
- reverse proxy configs and private-network access rules

## Design Note
Keep ERP, assistant, worker, integration, and intelligence services independently deployable.

## Private Proxy
- `render_nginx_config.py` builds an Nginx config from `.env`
- `AUTHORIZED_IPS` and `AUTHORIZED_NETWORKS` become Nginx `allow` rules
- only the proxy should publish host ports for user-facing access
- `areda-frontend` and `assistant-gateway` are intended to run on the private Docker network behind the proxy
- `ERPNEXT_UPSTREAM` now points at the internal `erpnext-frontend` service in the pilot compose stack

## Current Compose Scope
- `docker-compose.pilot.yml` builds and runs `areda-frontend` and `assistant-gateway`
- the reverse proxy publishes port `PROXY_PORT`
- `ollama`, `qdrant`, and `neo4j` stay on the internal Docker network
- `ERPNext` now runs as `erpnext-db`, `erpnext-configurator`, `erpnext-backend`, `erpnext-frontend`, `erpnext-websocket`, worker, scheduler, and redis services
- first-time site creation runs via the `erpnext-create-site` profile job
- `/erp/` is served by the internal `erpnext-frontend` container through the allowlisted proxy

## Boot Order
```text
python infra/render_nginx_config.py
docker compose --env-file .env -f infra/docker-compose.pilot.yml up -d --build
docker compose --env-file .env --profile setup -f infra/docker-compose.pilot.yml up erpnext-create-site
```

## Current Pilot Runtime
- `infra/erpnext/Dockerfile` builds the custom ERP image with `adaptive_erp`
- `scripts/docker/bootstrap_erp_localhost.py` seeds the local `erp.localhost` site with the pilot company, invoice, delivery, trip, and truck-status records needed for live assistant lookups
- `assistant-gateway` calls the ERP method `adaptive_erp.api.assistant.query_status` and only falls back locally if that ERP call fails

## Next Priority
- expand seeded master data into role-based pilot users and dispatcher workflows
- replace placeholder assistant logic with broader ERP retrieval coverage beyond invoice and truck status
