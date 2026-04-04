from dataclasses import dataclass
import os
from pathlib import Path


def _split_csv_env(name: str, default: str) -> list[str]:
    raw = os.getenv(name, default)
    return [item.strip() for item in raw.split(",") if item.strip()]


@dataclass
class Settings:
    service_name: str = "assistant-gateway"
    environment: str = os.getenv("APP_ENV", "development")
    default_company: str = os.getenv("DEFAULT_COMPANY", "Areda Pilot LLC")
    site_name: str = os.getenv("SITE_NAME", "pilot.localhost")
    bench_root: str = os.getenv("BENCH_ROOT", str(Path.home() / "adaptive-erp-bench"))
    app_name: str = os.getenv("APP_NAME", "Areda")
    erp_base_url: str = os.getenv("ERP_BASE_URL", "http://erpnext-frontend:8080")
    erp_site_name: str = os.getenv("ERP_SITE_NAME", "erp.localhost")
    erp_api_user: str = os.getenv("ERP_API_USER", "Administrator")
    erp_api_password: str = os.getenv("ERP_API_PASSWORD", "")
    authorized_ips: list[str] = None
    authorized_networks: list[str] = None
    allowed_origins: list[str] = None

    def __post_init__(self) -> None:
        if self.authorized_ips is None:
            self.authorized_ips = _split_csv_env("AUTHORIZED_IPS", "127.0.0.1,::1")
        if self.authorized_networks is None:
            self.authorized_networks = _split_csv_env("AUTHORIZED_NETWORKS", "")
        if self.allowed_origins is None:
            self.allowed_origins = _split_csv_env(
                "ALLOWED_ORIGINS",
                "http://127.0.0.1:5173,http://localhost:5173,http://127.0.0.1:4180,http://localhost:4180",
            )
