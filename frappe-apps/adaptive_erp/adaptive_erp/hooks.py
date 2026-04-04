app_name = "adaptive_erp"
app_title = "Adaptive ERP"
app_publisher = "Adaptive ERP Team"
app_description = "Custom Frappe app for adaptive ERP policies, recommendations, and assistant flows."
app_email = "engineering@example.com"
app_license = "Proprietary"

after_install = "adaptive_erp.setup.custom_fields.ensure_custom_fields"
after_migrate = [
    "adaptive_erp.setup.custom_fields.ensure_custom_fields",
    "adaptive_erp.setup.permissions.ensure_pilot_doctype_permissions",
]

doc_events = {
    "Sales Invoice": {
        "on_submit": "adaptive_erp.events.outbox.publish_sales_invoice_event",
    },
    "Delivery Note": {
        "on_submit": "adaptive_erp.events.outbox.publish_delivery_note_event",
    },
    "Delivery Trip": {
        "on_update": "adaptive_erp.events.outbox.publish_delivery_trip_event",
    },
    "Payment Entry": {
        "on_submit": "adaptive_erp.events.outbox.publish_payment_entry_event",
    },
    "Task": {
        "on_update": "adaptive_erp.events.outbox.publish_task_event",
    },
}
