from __future__ import annotations

from frappe.model.document import Document


class OperationalAlert(Document):
    def validate(self) -> None:
        self.status = self.status or "Open"
