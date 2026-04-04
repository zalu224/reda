from __future__ import annotations

import json
import os
from pathlib import Path

import frappe


SITE_NAME = os.getenv("SITE_NAME", "pilot.localhost")
BENCH_PATH = os.getenv("BENCH_PATH", str(Path.home() / "adaptive-erp-bench"))
SITES_PATH = os.path.join(BENCH_PATH, "sites")


def main() -> None:
    os.chdir(SITES_PATH)
    frappe.init(site=SITE_NAME, sites_path=SITES_PATH)
    frappe.connect()

    payload = {
        "site": SITE_NAME,
        "installed_apps": frappe.get_installed_apps(),
        "companies": frappe.get_all("Company", fields=["name", "default_currency", "country"]),
        "adaptive_doctypes": frappe.get_all(
            "DocType",
            filters={"module": "Adaptive Erp"},
            pluck="name",
        ),
        "outbox_event_count": frappe.db.count("Outbox Event"),
        "trip_status_update_count": frappe.db.count("Trip Status Update"),
        "users": frappe.get_all("User", filters={"enabled": 1}, pluck="name"),
    }

    print(json.dumps(payload, indent=2))
    frappe.destroy()


if __name__ == "__main__":
    main()
