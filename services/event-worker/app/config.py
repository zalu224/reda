from dataclasses import dataclass
import os


@dataclass
class Settings:
    service_name: str = "event-worker"
    environment: str = os.getenv("APP_ENV", "development")
    event_source: str = os.getenv("EVENT_SOURCE", "erpnext-outbox")
