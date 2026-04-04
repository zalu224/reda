from __future__ import annotations

from frappe.model.document import Document


class AutomationPolicy(Document):
    def validate(self) -> None:
        self.active = 1 if self.active in (None, "", 1, "1") else 0
