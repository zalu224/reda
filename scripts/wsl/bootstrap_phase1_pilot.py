from __future__ import annotations

import json
import os
from pathlib import Path

import frappe
from frappe.utils import add_days, now_datetime, nowdate
from frappe.utils.nestedset import get_root_of


SITE_NAME = os.getenv("SITE_NAME", "pilot.localhost")
BENCH_PATH = os.getenv("BENCH_PATH", str(Path.home() / "adaptive-erp-bench"))
SITES_PATH = os.path.join(BENCH_PATH, "sites")

COMPANY_NAME = os.getenv("PHASE1_COMPANY_NAME", "Areda Pilot LLC")
COMPANY_ABBR = os.getenv("PHASE1_COMPANY_ABBR", "APL")
ADMIN_EMAIL = os.getenv("PHASE1_ADMIN_EMAIL", "admin@areda.local")
ADMIN_PASSWORD = os.getenv("PHASE1_ADMIN_PASSWORD", "admin")
CUSTOMER_NAME = os.getenv("PHASE1_CUSTOMER_NAME", "Acme Pilot Customer")
ITEM_CODE = os.getenv("PHASE1_ITEM_CODE", "ARED-SVC-001")
ITEM_NAME = os.getenv("PHASE1_ITEM_NAME", "Adaptive ERP Pilot Service")
VEHICLE_ID = os.getenv("PHASE1_VEHICLE_ID", "17")


def init_site() -> None:
    os.chdir(SITES_PATH)
    frappe.init(site=SITE_NAME, sites_path=SITES_PATH)
    frappe.connect()


def complete_company_setup() -> None:
    if frappe.db.exists("Company", COMPANY_NAME):
        return

    current_year = now_datetime().year
    args = frappe._dict(
        {
        "currency": "USD",
        "full_name": "Pilot Administrator",
        "company_name": COMPANY_NAME,
        "timezone": "America/Los_Angeles",
        "company_abbr": COMPANY_ABBR,
        "industry": "Distribution",
        "country": "United States",
        "fy_start_date": f"{current_year}-01-01",
        "fy_end_date": f"{current_year}-12-31",
        "language": "english",
        "company_tagline": "Adaptive ERP pilot environment",
        "email": ADMIN_EMAIL,
        "password": ADMIN_PASSWORD,
        "chart_of_accounts": "Standard",
        }
    )

    from erpnext.setup.setup_wizard.setup_wizard import setup_complete

    setup_complete(args)
    frappe.db.commit()


def ensure_customer() -> str:
    if frappe.db.exists("Customer", CUSTOMER_NAME):
        return CUSTOMER_NAME

    customer = frappe.get_doc(
        {
            "doctype": "Customer",
            "customer_name": CUSTOMER_NAME,
            "customer_group": get_root_of("Customer Group"),
            "territory": get_root_of("Territory"),
        }
    )
    customer.insert(ignore_permissions=True)
    frappe.db.commit()
    return customer.name


def ensure_item() -> str:
    if frappe.db.exists("Item", ITEM_CODE):
        return ITEM_CODE

    item = frappe.get_doc(
        {
            "doctype": "Item",
            "item_code": ITEM_CODE,
            "item_name": ITEM_NAME,
            "description": "Service item for Adaptive ERP invoice and assistant validation.",
            "item_group": get_root_of("Item Group"),
            "stock_uom": "Nos",
            "is_stock_item": 0,
            "is_sales_item": 1,
            "include_item_in_manufacturing": 0,
        }
    )
    item.insert(ignore_permissions=True)
    frappe.db.commit()
    return item.name


def ensure_trip_status(company: str) -> str:
    existing = frappe.get_all(
        "Trip Status Update",
        filters={"company": company, "vehicle_id": VEHICLE_ID},
        fields=["name"],
        order_by="event_time desc, modified desc",
        limit=1,
    )
    if existing:
        return existing[0].name

    update = frappe.get_doc(
        {
            "doctype": "Trip Status Update",
            "company": company,
            "vehicle_id": VEHICLE_ID,
            "status": "In Transit",
            "location_text": "Manual update: east of Bakersfield on CA-58",
            "next_stop": "Acme Receiving Dock",
            "eta": now_datetime(),
            "delay_reason": "Traffic slowdown reported by dispatcher.",
            "update_source": "Manual",
            "event_time": now_datetime(),
            "notes": "Phase 1 pilot record for office assistant truck visibility.",
        }
    )
    update.insert(ignore_permissions=True)
    frappe.db.commit()
    return update.name


def ensure_invoice(company: str, customer: str, item_code: str) -> str:
    existing = frappe.get_all(
        "Sales Invoice",
        filters={"company": company, "customer": customer},
        fields=["name", "docstatus"],
        order_by="creation desc",
        limit=1,
    )
    if existing:
        return existing[0].name

    invoice = frappe.get_doc(
        {
            "doctype": "Sales Invoice",
            "company": company,
            "customer": customer,
            "posting_date": nowdate(),
            "due_date": add_days(nowdate(), 14),
            "update_stock": 0,
            "items": [
                {
                    "item_code": item_code,
                    "qty": 1,
                    "rate": 10550.25,
                }
            ],
        }
    )
    invoice.insert(ignore_permissions=True)
    invoice.submit()
    frappe.db.commit()
    return invoice.name


def summary() -> dict:
    company = frappe.get_all("Company", fields=["name", "abbr", "country", "default_currency"])
    outbox_events = frappe.get_all(
        "Outbox Event",
        fields=["name", "event_type", "entity_doctype", "entity_name", "occurred_at"],
        order_by="creation desc",
        limit=5,
    )
    trip_updates = frappe.get_all(
        "Trip Status Update",
        fields=["name", "vehicle_id", "status", "event_time", "company"],
        order_by="event_time desc, modified desc",
        limit=5,
    )
    invoices = frappe.get_all(
        "Sales Invoice",
        fields=["name", "customer", "status", "docstatus", "company"],
        order_by="creation desc",
        limit=5,
    )
    return {
        "site": SITE_NAME,
        "companies": company,
        "recent_invoices": invoices,
        "recent_trip_updates": trip_updates,
        "recent_outbox_events": outbox_events,
    }


def main() -> None:
    init_site()
    try:
        complete_company_setup()
        customer = ensure_customer()
        item_code = ensure_item()
        ensure_trip_status(COMPANY_NAME)
        ensure_invoice(COMPANY_NAME, customer, item_code)
        print(json.dumps(summary(), indent=2, default=str))
    finally:
        frappe.destroy()


if __name__ == "__main__":
    main()
