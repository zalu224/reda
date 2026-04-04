from dataclasses import dataclass
import os


@dataclass
class Settings:
    service_name: str = "intel-service"
    environment: str = os.getenv("APP_ENV", "development")
    namespace_strategy: str = os.getenv("INTELLIGENCE_NAMESPACE_STRATEGY", "company")
    llm_runtime: str = os.getenv("LLM_RUNTIME", "ollama")
    llm_model: str = os.getenv("LLM_MODEL", "qwen3:8b")
    embed_model: str = os.getenv("EMBED_MODEL", "Qwen/Qwen3-Embedding-0.6B")
    rerank_model: str = os.getenv("RERANK_MODEL", "Qwen/Qwen3-Reranker-0.6B")
    vector_db: str = os.getenv("VECTOR_DB", "qdrant")
    graph_db: str = os.getenv("GRAPH_DB", "neo4j")
