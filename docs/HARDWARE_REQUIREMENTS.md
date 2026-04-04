# Hardware Requirements

## Purpose
Capture the current hardware recommendation for the single-company internal pilot.

## Recommended Deployment Shape
- office users on CPU-only desktops or laptops
- one central AI server on the local network
- ERP server on the same machine for a tight pilot, or split later

## Recommendation
Start with one central GPU-enabled machine rather than buying GPUs for multiple office PCs.

## Why
- lower cost
- easier maintenance
- simpler security and backups
- better local model management
- cleaner path to company-scoped intelligence hosting

## Pilot Hardware Tiers

### Development Only
- CPU-only machine is acceptable
- suitable for scaffolding, event flows, and retrieval wiring
- not recommended for live assistant usage across the office

### Practical Pilot
- one local AI server
- modern multi-core CPU
- 64 GB RAM minimum
- 128 GB RAM preferred
- 2 TB NVMe SSD minimum
- 24 GB VRAM GPU minimum
- wired LAN connection

### Growth Tier
- stronger central GPU server
- 32 GB VRAM or higher for larger local models and heavier concurrent use
- consider separating ERP/database and AI services

## Local Model Guidance
- start with Ollama + Qwen3 8B
- keep embeddings and reranking local
- use Qdrant and Neo4j on the same internal network

## Current Decision
The project should assume:
- CPU-only user machines
- one central higher-powered GPU computer for local AI workloads
- telematics not required for MVP
- truck status comes from ERP and manual updates first
