from __future__ import annotations

import os
from pathlib import Path


ROOT = Path(__file__).resolve().parent
TEMPLATE_PATH = ROOT / "nginx" / "nginx.conf.template"
OUTPUT_PATH = ROOT / "nginx" / "generated" / "areda.conf"
ENV_PATH = ROOT.parent / ".env"


def load_dotenv(path: Path) -> None:
    if not path.exists():
        return
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        os.environ[key.strip()] = value.strip()


def split_csv(name: str, default: str = "") -> list[str]:
    raw = os.getenv(name, default)
    return [item.strip() for item in raw.split(",") if item.strip()]


def build_allow_rules() -> str:
    entries = []
    for ip in split_csv("AUTHORIZED_IPS", "127.0.0.1,::1"):
        entries.append(f"allow {ip};")
    for network in split_csv("AUTHORIZED_NETWORKS", ""):
        entries.append(f"allow {network};")
    entries.append("deny all;")
    return "\n".join(f"        {entry}" for entry in entries)


def render_template(template: str, values: dict[str, str]) -> str:
    rendered = template
    for key, value in values.items():
        rendered = rendered.replace(f"${{{key}}}", value)
    return rendered


def main() -> None:
    load_dotenv(ENV_PATH)
    template = TEMPLATE_PATH.read_text(encoding="utf-8")
    rendered = render_template(
        template,
        {
            "ALLOW_RULES": build_allow_rules(),
            "PROXY_SERVER_NAME": os.getenv("PROXY_SERVER_NAME", "_"),
            "FRONTEND_UPSTREAM": os.getenv("FRONTEND_UPSTREAM", "host.docker.internal:4180"),
            "ASSISTANT_GATEWAY_UPSTREAM": os.getenv("ASSISTANT_GATEWAY_UPSTREAM", "host.docker.internal:8000"),
            "ERPNEXT_UPSTREAM": os.getenv("ERPNEXT_UPSTREAM", "host.docker.internal:8001"),
        },
    )
    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT_PATH.write_text(rendered, encoding="utf-8")
    print(f"Wrote {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
