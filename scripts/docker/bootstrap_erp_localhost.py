from __future__ import annotations

import json
import os

import frappe
from frappe.utils import add_days, now_datetime, nowdate
from frappe.utils.nestedset import get_root_of

from adaptive_erp.operations.service import sync_operational_records


SITE_NAME = os.getenv("SITE_NAME", "erp.localhost")
BENCH_PATH = os.getenv("BENCH_PATH", "/home/frappe/frappe-bench")
SITES_PATH = os.path.join(BENCH_PATH, "sites")
COMPANY_NAME = os.getenv("PHASE1_COMPANY_NAME", "Areda Pilot LLC")
COMPANY_ABBR = os.getenv("PHASE1_COMPANY_ABBR", "APL")
ADMIN_EMAIL = os.getenv("PHASE1_ADMIN_EMAIL", "admin@areda.local")
ADMIN_PASSWORD = os.getenv("PHASE1_ADMIN_PASSWORD", "admin")
CUSTOMER_NAME = os.getenv("PHASE1_CUSTOMER_NAME", "Acme Pilot Customer")
SERVICE_ITEM_CODE = os.getenv("PHASE1_ITEM_CODE", "ARED-SVC-001")
SERVICE_ITEM_NAME = os.getenv("PHASE1_ITEM_NAME", "Adaptive ERP Pilot Service")
STOCK_ITEM_CODE = os.getenv("PHASE1_DELIVERY_ITEM_CODE", "ARED-STOCK-001")
STOCK_ITEM_NAME = os.getenv("PHASE1_DELIVERY_ITEM_NAME", "Adaptive ERP Pilot Stock Item")
VEHICLE_ID = os.getenv("PHASE1_VEHICLE_ID", "17")
VEHICLE_LICENSE = os.getenv("PHASE1_VEHICLE_LICENSE", "ARED-TRK-17")
DRIVER_NAME = os.getenv("PHASE1_DRIVER_NAME", "Areda Pilot Driver")
TRIP_STATUS = os.getenv("PHASE1_TRIP_STATUS", "Dispatched")
PAYMENT_AMOUNT = float(os.getenv("PHASE1_PAYMENT_AMOUNT", "3000"))
DISPATCHER_EMAIL = os.getenv("PHASE1_DISPATCHER_EMAIL", "dispatcher@areda.local")
AR_EMAIL = os.getenv("PHASE1_AR_EMAIL", "ar@areda.local")
EXEC_EMAIL = os.getenv("PHASE1_EXEC_EMAIL", "exec@areda.local")
PILOT_USER_PASSWORD = os.getenv("PHASE1_USER_PASSWORD", "AredaPilot!2026")

PILOT_ROLES = (
    "Areda Dispatcher",
    "Areda AR Clerk",
    "Areda Executive",
)


def ensure_company() -> None:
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


def ensure_role(role_name: str) -> str:
    if frappe.db.exists("Role", role_name):
        return role_name

    role = frappe.get_doc(
        {
            "doctype": "Role",
            "role_name": role_name,
            "desk_access": 1,
        }
    )
    role.insert(ignore_permissions=True)
    frappe.db.commit()
    return role.name


def ensure_pilot_users() -> dict[str, str]:
    for role_name in PILOT_ROLES:
        ensure_role(role_name)

    users = {
        DISPATCHER_EMAIL: {
            "first_name": "Dispatch",
            "last_name": "Lead",
            "roles": ("Areda Dispatcher", "Stock User", "Sales User"),
        },
        AR_EMAIL: {
            "first_name": "AR",
            "last_name": "Clerk",
            "roles": ("Areda AR Clerk", "Accounts User", "Sales User"),
        },
        EXEC_EMAIL: {
            "first_name": "Pilot",
            "last_name": "Executive",
            "roles": ("Areda Executive",),
        },
    }

    for email, config in users.items():
        if frappe.db.exists("User", email):
            user = frappe.get_doc("User", email)
        else:
            user = frappe.get_doc(
                {
                    "doctype": "User",
                    "email": email,
                    "first_name": config["first_name"],
                    "last_name": config["last_name"],
                    "enabled": 1,
                    "send_welcome_email": 0,
                    "new_password": PILOT_USER_PASSWORD,
                    "user_type": "System User",
                }
            )
            user.insert(ignore_permissions=True)

        existing_roles = {entry.role for entry in user.roles}
        for role_name in config["roles"]:
            if frappe.db.exists("Role", role_name) and role_name not in existing_roles:
                user.append("roles", {"role": role_name})
        user.save(ignore_permissions=True)
        frappe.db.commit()

        if not frappe.db.exists(
            "User Permission",
            {
                "user": email,
                "allow": "Company",
                "for_value": COMPANY_NAME,
            },
        ):
            permission = frappe.get_doc(
                {
                    "doctype": "User Permission",
                    "user": email,
                    "allow": "Company",
                    "for_value": COMPANY_NAME,
                    "apply_to_all_doctypes": 1,
                }
            )
            permission.insert(ignore_permissions=True)
            frappe.db.commit()

    return users


def ensure_automation_policies() -> list[str]:
    policies = [
        {
            "policy_name": f"{COMPANY_NAME} AR Reminder Drafts",
            "company": COMPANY_NAME,
            "domain": "AR",
            "action_type": "reminder_draft",
            "mode": "Draft",
            "confidence_threshold": 0.8,
            "amount_threshold": 5000,
            "approval_role": "Areda AR Clerk",
            "active": 1,
        },
        {
            "policy_name": f"{COMPANY_NAME} Delivery Delay Alerts",
            "company": COMPANY_NAME,
            "domain": "Logistics",
            "action_type": "delay_alert",
            "mode": "Suggest",
            "confidence_threshold": 0.7,
            "approval_role": "Areda Dispatcher",
            "active": 1,
        },
    ]

    created = []
    for payload in policies:
        if frappe.db.exists("Automation Policy", payload["policy_name"]):
            created.append(payload["policy_name"])
            continue
        doc = frappe.get_doc({"doctype": "Automation Policy", **payload})
        doc.insert(ignore_permissions=True)
        created.append(doc.name)
    frappe.db.commit()
    return created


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


def ensure_customer_address(customer_name: str) -> str:
    existing = frappe.get_all(
        "Dynamic Link",
        filters={
            "link_doctype": "Customer",
            "link_name": customer_name,
            "parenttype": "Address",
        },
        fields=["parent"],
        limit=1,
    )
    if existing:
        return existing[0].parent

    address = frappe.get_doc(
        {
            "doctype": "Address",
            "address_title": customer_name,
            "address_type": "Shipping",
            "address_line1": "100 Pilot Way",
            "city": "Bakersfield",
            "state": "California",
            "country": "United States",
            "pincode": "93301",
            "links": [
                {
                    "link_doctype": "Customer",
                    "link_name": customer_name,
                }
            ],
        }
    )
    address.insert(ignore_permissions=True)
    frappe.db.commit()
    return address.name


def ensure_service_item() -> str:
    if frappe.db.exists("Item", SERVICE_ITEM_CODE):
        return SERVICE_ITEM_CODE

    item = frappe.get_doc(
        {
            "doctype": "Item",
            "item_code": SERVICE_ITEM_CODE,
            "item_name": SERVICE_ITEM_NAME,
            "description": "Service item for Adaptive ERP invoice validation.",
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


def ensure_stock_item() -> str:
    if frappe.db.exists("Item", STOCK_ITEM_CODE):
        return STOCK_ITEM_CODE

    item = frappe.get_doc(
        {
            "doctype": "Item",
            "item_code": STOCK_ITEM_CODE,
            "item_name": STOCK_ITEM_NAME,
            "description": "Stock item used to validate delivery and trip workflows.",
            "item_group": get_root_of("Item Group"),
            "stock_uom": "Nos",
            "is_stock_item": 1,
            "include_item_in_manufacturing": 0,
        }
    )
    item.insert(ignore_permissions=True)
    frappe.db.commit()
    return item.name


def ensure_driver() -> str:
    existing = frappe.db.get_value("Driver", {"full_name": DRIVER_NAME}, "name")
    if existing:
        return existing

    driver = frappe.get_doc(
        {
            "doctype": "Driver",
            "full_name": DRIVER_NAME,
            "status": "Active",
            "cell_number": "555-010-0017",
            "license_number": "D-APL-17001",
            "issuing_date": nowdate(),
            "expiry_date": add_days(nowdate(), 365),
        }
    )
    driver.insert(ignore_permissions=True)
    frappe.db.commit()
    return driver.name


def ensure_vehicle() -> str:
    if frappe.db.exists("Vehicle", VEHICLE_LICENSE):
        return VEHICLE_LICENSE

    vehicle = frappe.get_doc(
        {
            "doctype": "Vehicle",
            "license_plate": VEHICLE_LICENSE,
            "make": "Freightliner",
            "model": "M2 Pilot",
            "last_odometer": 12500,
            "fuel_type": "Diesel",
            "uom": "Kilometer",
            "acquisition_date": nowdate(),
        }
    )
    vehicle.insert(ignore_permissions=True)
    frappe.db.commit()
    return vehicle.name


def get_default_warehouse() -> str:
    warehouses = frappe.get_all(
        "Warehouse",
        filters={"company": COMPANY_NAME, "is_group": 0},
        fields=["name"],
        order_by="creation asc",
        limit=1,
    )
    if not warehouses:
        raise RuntimeError(f"No leaf warehouse found for {COMPANY_NAME}")
    return warehouses[0].name


def ensure_material_receipt(item_code: str, warehouse: str) -> str | None:
    actual_qty = frappe.db.get_value("Bin", {"item_code": item_code, "warehouse": warehouse}, "actual_qty") or 0
    if float(actual_qty) >= 2:
        return None

    stock_entry = frappe.get_doc(
        {
            "doctype": "Stock Entry",
            "stock_entry_type": "Material Receipt",
            "company": COMPANY_NAME,
            "posting_date": nowdate(),
            "items": [
                {
                    "item_code": item_code,
                    "qty": 5,
                    "t_warehouse": warehouse,
                    "basic_rate": 100,
                }
            ],
        }
    )
    stock_entry.insert(ignore_permissions=True)
    stock_entry.submit()
    frappe.db.commit()
    return stock_entry.name


def ensure_delivery_note(customer_name: str, address_name: str, warehouse: str, item_code: str) -> str:
    existing = frappe.get_all(
        "Delivery Note",
        filters={"company": COMPANY_NAME, "customer": customer_name},
        fields=["name", "docstatus"],
        order_by="creation desc",
        limit=1,
    )
    if existing:
        note = frappe.get_doc("Delivery Note", existing[0].name)
        if note.docstatus == 0:
            note.submit()
            frappe.db.commit()
        return note.name

    note = frappe.get_doc(
        {
            "doctype": "Delivery Note",
            "company": COMPANY_NAME,
            "customer": customer_name,
            "posting_date": nowdate(),
            "set_warehouse": warehouse,
            "customer_address": address_name,
            "items": [
                {
                    "item_code": item_code,
                    "qty": 1,
                    "warehouse": warehouse,
                    "rate": 250,
                }
            ],
        }
    )
    note.insert(ignore_permissions=True)
    note.submit()
    frappe.db.commit()
    return note.name


def ensure_sales_order(customer_name: str, address_name: str, item_code: str) -> str:
    existing = frappe.get_all(
        "Sales Order",
        filters={"company": COMPANY_NAME, "customer": customer_name},
        fields=["name", "docstatus"],
        order_by="creation desc",
        limit=1,
    )
    if existing:
        order = frappe.get_doc("Sales Order", existing[0].name)
        if order.docstatus == 0:
            order.submit()
            frappe.db.commit()
        return order.name

    order = frappe.get_doc(
        {
            "doctype": "Sales Order",
            "company": COMPANY_NAME,
            "customer": customer_name,
            "transaction_date": nowdate(),
            "delivery_date": add_days(nowdate(), 1),
            "customer_address": address_name,
            "items": [
                {
                    "item_code": item_code,
                    "qty": 1,
                    "rate": 250,
                }
            ],
        }
    )
    order.insert(ignore_permissions=True)
    order.submit()
    frappe.db.commit()
    return order.name


def ensure_delivery_note_from_sales_order(sales_order_name: str, warehouse: str, address_name: str) -> str:
    from erpnext.selling.doctype.sales_order.sales_order import make_delivery_note

    existing = frappe.get_all(
        "Delivery Note Item",
        filters={"against_sales_order": sales_order_name},
        fields=["parent"],
        order_by="creation desc",
        limit=1,
    )
    if existing:
        note = frappe.get_doc("Delivery Note", existing[0].parent)
        if note.docstatus == 0:
            note.submit()
            frappe.db.commit()
        return note.name

    note = make_delivery_note(sales_order_name)
    note.set_warehouse = warehouse
    note.customer_address = address_name
    for item in note.items:
        item.warehouse = warehouse
    note.insert(ignore_permissions=True)
    note.submit()
    frappe.db.commit()
    return note.name


def ensure_linked_sales_invoice(delivery_note_name: str) -> str:
    existing_items = frappe.get_all(
        "Sales Invoice Item",
        filters={"delivery_note": delivery_note_name},
        fields=["parent"],
        order_by="creation desc",
        limit=1,
    )
    if existing_items:
        invoice = frappe.get_doc("Sales Invoice", existing_items[0].parent)
        if invoice.docstatus == 0:
            invoice.submit()
            frappe.db.commit()
        return invoice.name

    from erpnext.stock.doctype.delivery_note.delivery_note import make_sales_invoice

    invoice = make_sales_invoice(delivery_note_name)
    invoice.delivery_confirmation_pending = 1
    invoice.insert(ignore_permissions=True)
    invoice.submit()
    frappe.db.commit()
    return invoice.name


def ensure_service_invoice(customer_name: str, item_code: str) -> str:
    existing = frappe.get_all(
        "Sales Invoice",
        filters={"company": COMPANY_NAME, "customer": customer_name},
        fields=["name"],
        order_by="creation desc",
        limit=10,
    )
    for row in existing:
        invoice = frappe.get_doc("Sales Invoice", row.name)
        if any(getattr(item, "item_code", None) == item_code for item in invoice.items):
            invoice.db_set("due_date", add_days(nowdate(), -14), update_modified=False)
            invoice.db_set("delivery_confirmation_pending", 1, update_modified=False)
            frappe.db.commit()
            return invoice.name

    invoice = frappe.get_doc(
        {
            "doctype": "Sales Invoice",
            "company": COMPANY_NAME,
            "customer": customer_name,
            "posting_date": nowdate(),
            "due_date": add_days(nowdate(), 14),
            "update_stock": 0,
            "delivery_confirmation_pending": 1,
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
    invoice.db_set("due_date", add_days(nowdate(), -14), update_modified=False)
    invoice.db_set("delivery_confirmation_pending", 1, update_modified=False)
    frappe.db.commit()
    return invoice.name


def ensure_payment_entry(customer_name: str, invoice_name: str, amount: float) -> str:
    existing = frappe.get_all(
        "Payment Entry Reference",
        filters={"reference_doctype": "Sales Invoice", "reference_name": invoice_name, "docstatus": 1},
        fields=["parent"],
        order_by="creation desc",
        limit=1,
    )
    if existing:
        return existing[0].parent

    from erpnext.accounts.doctype.payment_entry.payment_entry import get_payment_entry

    payment_entry = get_payment_entry("Sales Invoice", invoice_name)
    payment_entry.posting_date = nowdate()
    payment_entry.party = customer_name
    payment_entry.paid_amount = min(float(payment_entry.paid_amount or 0), amount) or amount
    payment_entry.received_amount = min(float(payment_entry.received_amount or 0), amount) or amount
    if payment_entry.references:
        payment_entry.references[0].allocated_amount = min(float(payment_entry.references[0].outstanding_amount or amount), amount)
    payment_entry.insert(ignore_permissions=True)
    payment_entry.submit()
    frappe.db.commit()
    return payment_entry.name


def ensure_delivery_trip(
    customer_name: str,
    address_name: str,
    driver_name: str,
    vehicle_name: str,
    delivery_note_name: str,
) -> str:
    existing = frappe.get_all(
        "Delivery Trip",
        filters={"company": COMPANY_NAME, "vehicle": vehicle_name},
        fields=["name", "docstatus"],
        order_by="creation desc",
        limit=1,
    )
    if existing:
        trip = frappe.get_doc("Delivery Trip", existing[0].name)
        stop = trip.delivery_stops[0]
        if not stop.delivery_note:
            stop.delivery_note = delivery_note_name
            stop.customer = customer_name
            stop.address = address_name
            trip.flags.ignore_validate_update_after_submit = True
            trip.save(ignore_permissions=True)
            frappe.db.commit()
        return trip.name

    trip = frappe.get_doc(
        {
            "doctype": "Delivery Trip",
            "company": COMPANY_NAME,
            "driver": driver_name,
            "vehicle": vehicle_name,
            "departure_time": now_datetime(),
            "delivery_stops": [
                {
                    "customer": customer_name,
                    "address": address_name,
                    "delivery_note": delivery_note_name,
                    "estimated_arrival": now_datetime(),
                    "details": "Phase 2 live assistant pilot stop.",
                }
            ],
        }
    )
    trip.insert(ignore_permissions=True)
    trip.submit()
    frappe.db.commit()
    return trip.name


def ensure_trip_status_update(trip_name: str) -> str:
    existing = frappe.get_all(
        "Trip Status Update",
        filters={"company": COMPANY_NAME, "vehicle_id": VEHICLE_ID},
        fields=["name"],
        order_by="event_time desc, modified desc",
        limit=1,
    )
    payload = {
        "company": COMPANY_NAME,
        "vehicle_id": VEHICLE_ID,
        "delivery_trip": trip_name,
        "status": "Delayed",
        "location_text": "Truck departed the yard and is en route to the pilot customer.",
        "next_stop": CUSTOMER_NAME,
        "eta": add_days(now_datetime(), 0),
        "delay_reason": "Traffic slowdown reported by dispatcher.",
        "update_source": "Manual",
        "event_time": now_datetime(),
        "notes": "Seeded Docker-local trip status for assistant validation.",
    }

    if existing:
        doc = frappe.get_doc("Trip Status Update", existing[0].name)
        doc.update(payload)
        doc.save(ignore_permissions=True)
        frappe.db.commit()
        return doc.name

    doc = frappe.get_doc({"doctype": "Trip Status Update", **payload})
    doc.insert(ignore_permissions=True)
    frappe.db.commit()
    return doc.name


def build_summary() -> dict:
    companies = frappe.get_all(
        "Company",
        fields=["name", "abbr", "country", "default_currency"],
        order_by="creation asc",
    )
    trip_updates = frappe.get_all(
        "Trip Status Update",
        fields=["name", "vehicle_id", "status", "delivery_trip", "event_time", "company"],
        order_by="event_time desc, modified desc",
        limit=5,
    )
    invoices = frappe.get_all(
        "Sales Invoice",
        fields=["name", "customer", "status", "docstatus", "company", "grand_total", "outstanding_amount"],
        order_by="creation desc",
        limit=5,
    )
    query_logs = frappe.get_all(
        "Assistant Query Log",
        fields=["name", "company", "intent", "confidence", "creation"],
        order_by="creation desc",
        limit=5,
    )
    users = frappe.get_all(
        "User",
        filters={"email": ["in", [DISPATCHER_EMAIL, AR_EMAIL, EXEC_EMAIL]]},
        fields=["email", "enabled"],
        order_by="email asc",
    )
    policies = frappe.get_all(
        "Automation Policy",
        filters={"company": COMPANY_NAME},
        fields=["name", "domain", "action_type", "mode", "approval_role", "active"],
        order_by="creation asc",
        limit=10,
    )
    return {
        "site": SITE_NAME,
        "companies": companies,
        "recent_invoices": invoices,
        "recent_trip_updates": trip_updates,
        "recent_query_logs": query_logs,
        "pilot_users": users,
        "automation_policies": policies,
    }


def main() -> None:
    os.chdir(SITES_PATH)
    frappe.init(site=SITE_NAME, sites_path=SITES_PATH)
    frappe.connect()
    try:
        ensure_company()
        ensure_pilot_users()
        customer_name = ensure_customer()
        address_name = ensure_customer_address(customer_name)
        service_item = ensure_service_item()
        stock_item = ensure_stock_item()
        driver_name = ensure_driver()
        vehicle_name = ensure_vehicle()
        warehouse = get_default_warehouse()
        ensure_material_receipt(stock_item, warehouse)
        sales_order_name = ensure_sales_order(customer_name, address_name, stock_item)
        delivery_note_name = ensure_delivery_note_from_sales_order(sales_order_name, warehouse, address_name)
        linked_invoice_name = ensure_linked_sales_invoice(delivery_note_name)
        service_invoice_name = ensure_service_invoice(customer_name, service_item)
        payment_entry_name = ensure_payment_entry(customer_name, linked_invoice_name, PAYMENT_AMOUNT)
        policy_names = ensure_automation_policies()
        trip_name = ensure_delivery_trip(
            customer_name,
            address_name,
            driver_name,
            vehicle_name,
            delivery_note_name,
        )
        trip_status_name = ensure_trip_status_update(trip_name)
        operational_records = sync_operational_records(COMPANY_NAME)
        print(
            json.dumps(
                {
                    "seeded_company": COMPANY_NAME,
                    "sales_order": sales_order_name,
                    "delivery_note": delivery_note_name,
                    "linked_invoice": linked_invoice_name,
                    "service_invoice": service_invoice_name,
                    "payment_entry": payment_entry_name,
                    "automation_policies": policy_names,
                    "operational_records": operational_records,
                    "delivery_trip": trip_name,
                    "trip_status_update": trip_status_name,
                    "summary": build_summary(),
                },
                indent=2,
                default=str,
            )
        )
    finally:
        frappe.destroy()


if __name__ == "__main__":
    main()
