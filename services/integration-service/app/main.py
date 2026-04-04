from app.config import Settings


def healthcheck() -> dict:
    settings = Settings()
    return {
        "service": settings.service_name,
        "environment": settings.environment,
        "telemetry_mode": settings.telemetry_mode,
        "status": "ok",
    }


if __name__ == "__main__":
    print(healthcheck())
