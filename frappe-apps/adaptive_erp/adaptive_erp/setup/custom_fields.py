from __future__ import annotations

import frappe
from frappe.custom.doctype.custom_field.custom_field import create_custom_fields


def ensure_custom_fields() -> None:
    custom_fields = {
        "Sales Invoice": [
            {
                "fieldname": "delivery_confirmation_pending",
                "label": "Delivery Confirmation Pending",
                "fieldtype": "Check",
                "default": "0",
                "insert_after": "status",
                "description": "Marks invoices waiting on customer delivery confirmation for assistant blocker reporting.",
            }
        ]
    }

    create_custom_fields(custom_fields, update=True)
    frappe.db.commit()
