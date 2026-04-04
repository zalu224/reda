from app.config import Settings


def healthcheck() -> dict:
    settings = Settings()
    return {
        "service": settings.service_name,
        "environment": settings.environment,
        "namespace_strategy": settings.namespace_strategy,
        "llm_runtime": settings.llm_runtime,
        "llm_model": settings.llm_model,
        "vector_db": settings.vector_db,
        "graph_db": settings.graph_db,
        "status": "ok",
    }


if __name__ == "__main__":
    print(healthcheck())
