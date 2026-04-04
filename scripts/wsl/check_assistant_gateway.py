from __future__ import annotations

import json
import sys
from pathlib import Path


PROJECT_ROOT = Path("/mnt/c/Users/Aaron/Desktop/proj")
sys.path.insert(0, str(PROJECT_ROOT / "services" / "assistant-gateway"))

from app.main import AssistantQuery, assistant_query  # noqa: E402


def main() -> None:
    payloads = [
        AssistantQuery(query="Where is truck 17?", company="Areda Pilot LLC"),
        AssistantQuery(query="Where is invoice ACC-SINV-2026-00002?", company="Areda Pilot LLC"),
    ]

    for idx, payload in enumerate(payloads):
        print(json.dumps(assistant_query(payload), indent=2, default=str))
        if idx < len(payloads) - 1:
            print("---")


if __name__ == "__main__":
    main()
