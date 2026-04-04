from app.config import Settings


def healthcheck() -> dict:
    settings = Settings()
    return {
        "service": settings.service_name,
        "environment": settings.environment,
        "event_source": settings.event_source,
        "status": "ok",
    }


if __name__ == "__main__":
    print(healthcheck())
