# Local LLM Stack Recommendation

## Goal
Recommend a free or downloadable local model stack suitable for a single-company internal pilot, with a path to a vector-plus-graph end state.

## Recommended Stack

### Inference Runtime
- Pilot default: Ollama
- Scale-up path: vLLM or SGLang on dedicated GPU infrastructure

### Chat and Reasoning Model
- Pilot default: Qwen3 `8B` or `14B`
- Higher-capability local server option: Qwen3 `30B`

### Embeddings
- Pilot default: Qwen3-Embedding-`0.6B`
- Upgrade path: Qwen3-Embedding-`4B`

### Reranking
- Pilot default: Qwen3-Reranker-`0.6B`
- Upgrade path: Qwen3-Reranker-`4B`

### Vector Database
- Recommended: Qdrant OSS

### Graph Database
- Recommended: Neo4j Community Edition

## Recommended Pilot Architecture
- Ollama serving Qwen3 for assistant and agent reasoning
- local embedding service using Qwen3-Embedding-0.6B
- Qdrant for dense and later hybrid retrieval
- Neo4j Community Edition for relationship queries and explanation support

## Hardware Guidance

### Minimum Pilot
- one local or office server
- CPU acceptable for early integration work
- GPU strongly recommended for usable response times

### Practical Pilot
- NVIDIA GPU server with enough VRAM to run an 8B or 14B model comfortably
- enough RAM for Qdrant, Neo4j, ERP services, and document ingestion
- SSD storage for model weights, vector index, graph store, and attachments

## Recommendation
For your pilot, use:
- Ollama
- Qwen3 `8B` first
- Qwen3-Embedding-`0.6B`
- Qwen3-Reranker-`0.6B`
- Qdrant
- Neo4j Community Edition

Then upgrade to:
- Qwen3 `14B` or `30B`
- Qwen3-Embedding-`4B`
- Qwen3-Reranker-`4B`

## Sources
- [Qwen3 official repo](https://github.com/QwenLM/Qwen3)
- [Qwen3 Embedding official repo](https://github.com/QwenLM/Qwen3-Embedding)
- [Ollama docs](https://docs.ollama.com/)
- [Ollama Qwen3 library page](https://ollama.com/library/qwen3)
- [Qdrant documentation](https://qdrant.tech/documentation/)
- [Neo4j Community Edition](https://neo4j.com/product/community-edition/)
