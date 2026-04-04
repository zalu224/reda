# Adaptive ERP Platform Decisions Needed

## Purpose
These are the highest-value decisions that should be answered early because they affect implementation order, integration shape, and governance.

## Resolved Decisions
- initial operating model: single-company internal pilot
- deployment model: internal/self-hosted pilot
- pilot domain priority: combined invoice plus delivery pilot
- truck status source for MVP: ERP/manual trip updates first
- future direction: each company gets its own intelligence boundary

## Decision 1: Future Tenancy Shape
- separate company-scoped intelligence namespaces in one platform
- fully isolated deployments per company

Why it matters:
- affects data isolation, permissions, environment setup, and policy design

## Decision 2: First Telematics Provider
- asset tracker hardware plus mobile network
- fleet dashcam/ELD vendor
- mobile app plus driver phone location as interim bridge

Why it matters:
- affects tenancy model, auth strategy, observability, and infrastructure choices

## Decision 3: First Document Intake Source
- manual attachment upload
- OCR provider for invoice and shipping docs

Why it matters:
- affects whether truck status assistant is real-time in MVP or only ERP-linked

## Decision 4: LLM and Retrieval Stack
- model provider
- vector store choice
- whether graph DB is needed in MVP

Why it matters:
- affects cost, latency, hosting, and implementation complexity

## Recommended Defaults
- single company pilot
- self-hosted internal pilot
- combined invoice plus delivery pilot
- manual attachment upload first, OCR second
- minimal graph links in MVP without a dedicated graph DB unless complexity forces it
- text-first assistant, voice later
