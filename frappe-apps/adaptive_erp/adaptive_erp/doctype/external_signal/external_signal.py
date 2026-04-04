from __future__ import annotations

import json

from frappe.model.document import Document


class ExternalSignal(Document):
    def validate(self) -> None:
        if self.payload_json:
            json.loads(self.payload_json)
