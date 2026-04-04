from __future__ import annotations

import frappe
from frappe.permissions import add_permission, update_permission_property


PILOT_DOCTYPE_PERMISSIONS = {
    "Trip Status Update": [
        {"role": "Areda Dispatcher", "read": 1, "write": 1, "create": 1},
        {"role": "Areda Executive", "read": 1},
    ],
    "Assistant Query Log": [
        {"role": "Areda Executive", "read": 1},
        {"role": "Areda AR Clerk", "read": 1},
    ],
    "Automation Policy": [
        {"role": "Areda Executive", "read": 1},
    ],
    "Operational Alert": [
        {"role": "Areda Dispatcher", "read": 1},
        {"role": "Areda Executive", "read": 1},
    ],
    "Recommendation": [
        {"role": "Areda AR Clerk", "read": 1},
        {"role": "Areda Dispatcher", "read": 1},
        {"role": "Areda Executive", "read": 1},
    ],
}


def ensure_pilot_doctype_permissions() -> None:
    for doctype_name, permission_rows in PILOT_DOCTYPE_PERMISSIONS.items():
        for payload in permission_rows:
            role = payload["role"]
            existing = {
                row.role
                for row in frappe.get_all(
                    "Custom DocPerm",
                    filters={"parent": doctype_name, "permlevel": 0},
                    fields=["role"],
                )
            }
            if role not in existing:
                add_permission(doctype_name, role, 0)
            for permission_type in ("read", "write", "create", "delete"):
                if permission_type in payload:
                    update_permission_property(
                        doctype_name,
                        role,
                        0,
                        permission_type,
                        payload[permission_type],
                        validate=False,
                    )
    frappe.db.commit()
