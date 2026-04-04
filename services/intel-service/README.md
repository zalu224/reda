# intel-service

This service owns the MiroFish-inspired intelligence layer.

## Responsibilities
- retrieval and enterprise memory
- entity linking and graph updates
- recommendation generation
- explanation generation
- simulation scenarios
- feedback-based calibration

## MVP Scope
- invoice and delivery related retrieval
- rationale generation
- company-aware recommendation context

## Out of Scope for MVP
- broad autonomous execution
- large-scale simulation coverage across all domains

## Local Pilot Stack
- local LLM runtime: Ollama
- chat model: Qwen3 8B initially
- embeddings: Qwen3-Embedding 0.6B
- reranking: Qwen3-Reranker 0.6B
- vector store: Qdrant
- graph store: Neo4j Community Edition
