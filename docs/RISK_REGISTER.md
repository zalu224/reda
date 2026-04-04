# Adaptive ERP Platform Risk Register

## Risk Register

| ID | Risk | Impact | Likelihood | Mitigation | Owner |
| --- | --- | --- | --- | --- | --- |
| R1 | Assistant returns plausible but incorrect business answers. | High | Medium | Retrieval grounding, source links, confidence thresholds, QA test set. | Product + AI |
| R2 | Automation executes an inappropriate action. | High | Medium | Draft-first rollout, policy gates, approval thresholds, audit logs. | Platform |
| R3 | ERP and intelligence layer become inconsistent. | High | Medium | Event reconciliation, idempotent consumers, replay tooling. | Data Platform |
| R4 | Poor master data quality reduces recommendation value. | High | High | Data quality checks, naming standards, cleanup backlog. | Business Ops |
| R5 | GPS or telemetry feeds are stale or missing. | Medium | Medium | Freshness tracking, degraded-mode answers, provider health monitoring. | Integrations |
| R6 | Users over-trust assistant output. | High | Medium | Source citations, explainability, approval requirements for material actions. | Product |
| R7 | Project scope expands too broadly too early. | High | High | Tight MVP scope, phased roadmap, KPI-based prioritization. | Product |
| R8 | Permission model leaks sensitive finance or personnel data. | High | Low | Role-based filtering before response generation, security reviews, audit tests. | Security |
| R9 | Simulation outputs are treated as certainty. | Medium | Medium | Label simulations clearly, show assumptions, compare forecast vs actual. | AI |
| R10 | Recommendation quality degrades over time. | Medium | Medium | Outcome tracking, drift monitoring, scheduled recalibration. | AI |

## Top Risks for MVP
- R1 assistant correctness
- R2 automation overreach
- R4 data quality
- R7 scope control

## Risk Review Cadence
- Weekly during MVP build
- Biweekly during pilot rollout
- Monthly after production stabilization
