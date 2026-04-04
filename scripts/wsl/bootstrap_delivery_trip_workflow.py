from __future__ import annotations

import json
import os
from pathlib import Path

import frappe
from frappe.utils import now_datetime, nowdate
from frappe.utils.nestedset import get_root_of


SITE_NAME = os.getenv("SITE_NAME", "pilot.localhost")
BENCH_PATH = os.getenv("BENCH_PATH", str(Path.home() / "adaptive-erp-bench"))
SITES_PATH = os.path.join(BENCH_PATH, "sites")

COMPANY_NAME = os.getenv("PHASE1_COMPANY_NAME", "Areda Pilot LLC")
CUSTOMER_NAME = os.getenv("PHASE1_CUSTOMER_NAME", "Acme Pilot Customer")
VEHICLE_ID = os.getenv("PHASE1_VEHICLE_ID", "17")
VEHICLE_LICENSE = os.getenv("PHASE1_VEHICLE_LICENSE", "ARED-TRK-17")
DRIVER_NAME = os.getenv("PHASE1_DRIVER_NAME", "Areda Pilot Driver")
DELIVERY_ITEM_CODE = os.getenv("PHASE1_DELIVERY_ITEM_CODE", "ARED-STOCK-001")
DELIVERY_ITEM_NAME = os.getenv("PHASE1_DELIVERY_ITEM_NAME", "Adaptive ERP Pilot Stock Item")


def init_site() -> None:
    os.chdir(SITES_PATH)
    frappe.init(site=SITE_NAME, sites_path=SITES_PATH)
    frappe.connect()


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
            "expiry_date": "2027-03-24",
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


def ensure_stock_item() -> str:
    if frappe.db.exists("Item", DELIVERY_ITEM_CODE):
        return DELIVERY_ITEM_CODE

    item = frappe.get_doc(
        {
            "doctype": "Item",
            "item_code": DELIVERY_ITEM_CODE,
            "item_name": DELIVERY_ITEM_NAME,
            "description": "Stock item used to validate the delivery workflow in Phase 1.",
            "item_group": get_root_of("Item Group"),
            "stock_uom": "Nos",
            "is_stock_item": 1,
            "include_item_in_manufacturing": 0,
        }
    )
    item.insert(ignore_permissions=True)
    frappe.db.commit()
    return item.name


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
    invoice.insert(ignore_permissions=True)
    invoice.submit()
    frappe.db.commit()
    return invoice.name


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
                    "details": "Phase 1 pilot stop for live trip visibility.",
                }
            ],
        }
    )
    trip.insert(ignore_permissions=True)
    trip.submit()
    frappe.db.commit()
    return trip.name


def link_trip_status(trip_name: str) -> str:
    existing = frappe.get_all(
        "Trip Status Update",
        filters={"company": COMPANY_NAME, "vehicle_id": VEHICLE_ID},
        fields=["name"],
        order_by="event_time desc, modified desc",
        limit=1,
    )
    if existing:
        doc = frappe.get_doc("Trip Status Update", existing[0].name)
        doc.delivery_trip = trip_name
        doc.status = "Dispatched"
        doc.next_stop = CUSTOMER_NAME
        doc.location_text = "Truck departed the yard and is en route to the pilot customer."
        doc.event_time = now_datetime()
        doc.save(ignore_permissions=True)
        frappe.db.commit()
        return doc.name

    doc = frappe.get_doc(
        {
            "doctype": "Trip Status Update",
            "company": COMPANY_NAME,
            "vehicle_id": VEHICLE_ID,
            "delivery_trip": trip_name,
            "status": "Dispatched",
            "location_text": "Truck departed the yard and is en route to the pilot customer.",
            "next_stop": CUSTOMER_NAME,
            "eta": now_datetime(),
            "update_source": "Manual",
            "event_time": now_datetime(),
            "notes": "Phase 1 delivery trip linkage.",
        }
    )
    doc.insert(ignore_permissions=True)
    frappe.db.commit()
    return doc.name


def summary(trip_name: str, invoice_name: str) -> dict:
    trip = frappe.get_doc("Delivery Trip", trip_name)
    invoice = frappe.get_doc("Sales Invoice", invoice_name)
    outbox_events = frappe.get_all(
        "Outbox Event",
        filters={"entity_doctype": ["in", ["Delivery Trip", "Delivery Note", "Sales Invoice"]]},
        fields=["name", "event_type", "entity_name", "occurred_at"],
        order_by="creation desc",
        limit=5,
    )
    return {
        "site": SITE_NAME,
        "linked_sales_invoice": {
            "name": invoice.name,
            "status": invoice.status,
            "docstatus": invoice.docstatus,
            "customer": invoice.customer,
            "delivery_notes": sorted(
                {
                    row.delivery_note
                    for row in invoice.items
                    if getattr(row, "delivery_note", None)
                }
            ),
        },
        "delivery_trip": {
            "name": trip.name,
            "status": trip.status,
            "docstatus": trip.docstatus,
            "vehicle": trip.vehicle,
            "driver": trip.driver,
            "stop_count": len(trip.delivery_stops),
            "delivery_notes": [stop.delivery_note for stop in trip.delivery_stops if stop.delivery_note],
        },
        "delivery_trip_outbox_events": outbox_events,
        "linked_trip_status_updates": frappe.get_all(
            "Trip Status Update",
            filters={"delivery_trip": trip.name},
            fields=["name", "vehicle_id", "status", "event_time"],
            order_by="event_time desc",
            limit=5,
        ),
    }


def main() -> None:
    init_site()
    try:
        address_name = ensure_customer_address(CUSTOMER_NAME)
        driver_name = ensure_driver()
        vehicle_name = ensure_vehicle()
        warehouse = get_default_warehouse()
        item_code = ensure_stock_item()
        ensure_material_receipt(item_code, warehouse)
        delivery_note_name = ensure_delivery_note(CUSTOMER_NAME, address_name, warehouse, item_code)
        invoice_name = ensure_linked_sales_invoice(delivery_note_name)
        trip_name = ensure_delivery_trip(
            CUSTOMER_NAME,
            address_name,
            driver_name,
            vehicle_name,
            delivery_note_name,
        )
        link_trip_status(trip_name)
        print(json.dumps(summary(trip_name, invoice_name), indent=2, default=str))
    finally:
        frappe.destroy()


if __name__ == "__main__":
    main()
