from dataclasses import dataclass
import os


@dataclass
class Settings:
    service_name: str = "integration-service"
    environment: str = os.getenv("APP_ENV", "development")
    telemetry_mode: str = os.getenv("TELEMETRY_MODE", "manual")
