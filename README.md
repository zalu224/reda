# Areda

Areda is a private business operating system built on ERPNext/Frappe and extended with a MiroFish-inspired intelligence connector. ERPNext remains the system of record for transactions, approvals, and financial control. The intelligence layer builds company memory, explains operational state, generates recommendations, powers simulations, and supports a daily office assistant.

## Pilot Assumptions
- first rollout is a single-company internal pilot
- deployment is local/private and should only be reachable from allowlisted business IPs
- each company will eventually have its own isolated MiroFish-style intelligence context
- the pilot is text-first, with voice deferred until the assistant proves operationally useful
- truck status starts from ERP and manual updates first, with telematics added after hardware and provider selection

## Product Goals
- trusted ERP execution
- explainable automation
- company-specific intelligence
- assistant-driven business lookup and action support
- controlled autonomy with policy gating and auditability

## MVP Focus
- invoice status assistant
- truck and delivery status assistant
- blocker explanation
- recurring and event-driven invoice drafts
- AR reminder drafts
- delivery trip recommendations
- recommendation logging and policy gating

## Architecture Summary
- `ERPNext / Frappe`: source of truth
- `adaptive_erp`: custom app for DocTypes, hooks, APIs, dashboards, and review flows
- `intel-service`: company-scoped retrieval, graph, explanation, recommendation, and simulation
- `event-worker`: event normalization and async processing
- `integration-service`: GPS, OCR, maps, email, banking, and external signals
- `assistant-gateway`: text and later voice orchestration

## Private Access
- Default frontend dev/preview binding is `127.0.0.1` only.
- Production/static serving should use `frontend/scripts/private-serve.mjs`.
- The assistant API also rejects requests unless the client IP matches `AUTHORIZED_IPS` or `AUTHORIZED_NETWORKS`.
- Browser access is further limited to `ALLOWED_ORIGINS`.
- A reverse proxy can sit in front of the stack and allow only approved IPs or CIDR ranges from `AUTHORIZED_IPS` and `AUTHORIZED_NETWORKS`.
- Expose the service only on a private LAN, VPN, or explicitly approved business network. Do not place it on the public internet.

Example private run:
```text
cd frontend
npm run build
$env:PRIVATE_BIND_HOST="0.0.0.0"
$env:PRIVATE_PORT="4180"
$env:AUTHORIZED_IPS="127.0.0.1,::1,192.168.1.20,192.168.1.21"
npm run serve:private
```

Example reverse proxy setup:
```text
python infra/render_nginx_config.py
docker compose --env-file .env -f infra/docker-compose.pilot.yml up -d
```

The proxy serves:
- `/` -> private frontend
- `/api/assistant/` -> assistant gateway
- `/erp/` -> ERPNext upstream defined by `ERPNEXT_UPSTREAM`

Example containerized local stack:
```text
python infra/render_nginx_config.py
docker compose --env-file .env -f infra/docker-compose.pilot.yml up -d --build
docker compose --env-file .env --profile setup -f infra/docker-compose.pilot.yml up erpnext-create-site
```

Current infrastructure boundary:
- `areda-proxy`, `areda-frontend`, and `assistant-gateway` are containerized in this repo.
- `ERPNext` is now containerized in this repo using the same service topology as the official `frappe_docker` single-stack setup.
- The ERP route is served internally at `/erp/` through `erpnext-frontend`.
- First boot requires the one-time `erpnext-create-site` job.

ERP login defaults for the local stack:
- Site: `erp.localhost`
- Username: `Administrator`
- Password: value of `ERPNEXT_ADMIN_PASSWORD` in `.env`

Current implementation status:
- the ERP stack now runs from a custom image that includes `frappe-apps/adaptive_erp`
- `adaptive_erp` is installed on `erp.localhost`
- the assistant gateway is wired to the live ERP site over HTTP and logs queries into `Assistant Query Log`
- a Docker-native seed script exists at `scripts/docker/bootstrap_erp_localhost.py` to bootstrap the local pilot company and working invoice/truck records

Seed the local ERP pilot data:
```text
Get-Content scripts/docker/bootstrap_erp_localhost.py | docker exec -i -e SITE_NAME=erp.localhost -e BENCH_PATH=/home/frappe/frappe-bench infra-erpnext-backend-1 /home/frappe/frappe-bench/env/bin/python -
```

## Repo Layout
```text
docs/
frappe-apps/
  adaptive_erp/
infra/
schemas/
  api/
  event/
services/
  assistant-gateway/
  event-worker/
  integration-service/
  intel-service/
```

## Key Documents
- `docs/PRD.md`
- `docs/ARCHITECTURE.md`
- `docs/HARDWARE_REQUIREMENTS.md`
- `docs/DOMAIN_MODEL.md`
- `docs/EVENT_SCHEMA.md`
- `docs/API_SPEC.md`
- `docs/DOCTYPE_CATALOG.md`
- `docs/IMPLEMENTATION_BLUEPRINT.md`
- `docs/INSTALL_WSL_PHASE1.md`
- `docs/ENGINEERING_BACKLOG.md`
- `docs/LOCAL_LLM_STACK.md`
- `docs/MVP_ROADMAP.md`
- `docs/RISK_REGISTER.md`
- `docs/AUTOMATION_POLICY_MODEL.md`
- `docs/DECISIONS_NEEDED.md`
- `docs/TELEMATICS_RECOMMENDATION.md`
- `docs/phases/`

## Guiding Constraints
- No autonomous GL postings.
- No silent master-data mutation.
- Assistant answers must be retrieval-grounded.
- Simulation must not mutate live ERP state.
- Human override must always exist.
