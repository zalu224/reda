from datetime import datetime, timezone
import json
from uuid import uuid4

try:
    import frappe
    from frappe.utils import now_datetime
except ImportError:  # pragma: no cover - local scaffolding without Frappe installed
    frappe = None
    now_datetime = None


def _build_event(doc, event_type: str) -> dict:
    occurred_at = (
        now_datetime().replace(microsecond=0).strftime("%Y-%m-%d %H:%M:%S")
        if now_datetime is not None
        else datetime.now(timezone.utc).replace(microsecond=0).strftime("%Y-%m-%d %H:%M:%S")
    )
    return {
        "event_id": str(uuid4()),
        "event_type": event_type,
        "event_version": 1,
        "source": "erpnext",
        "occurred_at": occurred_at,
        "entity": {
            "doctype": getattr(doc, "doctype", None),
            "name": getattr(doc, "name", None),
        },
        "payload": {
            "company": getattr(doc, "company", None),
            "docstatus": getattr(doc, "docstatus", None),
            "modified": getattr(doc, "modified", None),
            "owner": getattr(doc, "owner", None),
            "status": getattr(doc, "status", None),
            "posting_date": str(getattr(doc, "posting_date", None) or ""),
        },
    }


def _persist_event(event: dict) -> dict:
    if frappe is None:
        return event

    frappe.get_doc(
        {
            "doctype": "Outbox Event",
            "event_type": event["event_type"],
            "source_system": event["source"],
            "entity_doctype": event["entity"]["doctype"],
            "entity_name": event["entity"]["name"],
            "company": event["payload"].get("company"),
            "occurred_at": event["occurred_at"],
            "payload_json": json.dumps(event["payload"], default=str),
        }
    ).insert(ignore_permissions=True)
    return event


def publish_sales_invoice_event(doc, method=None) -> dict:
    return _persist_event(_build_event(doc, "sales_invoice.submitted"))


def publish_delivery_note_event(doc, method=None) -> dict:
    return _persist_event(_build_event(doc, "delivery_note.submitted"))


def publish_delivery_trip_event(doc, method=None) -> dict:
    return _persist_event(_build_event(doc, "delivery_trip.updated"))


def publish_payment_entry_event(doc, method=None) -> dict:
    return _persist_event(_build_event(doc, "payment_entry.submitted"))


def publish_task_event(doc, method=None) -> dict:
    return _persist_event(_build_event(doc, "task.updated"))
