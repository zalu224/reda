from __future__ import annotations

import json

from frappe.model.document import Document


class OutboxEvent(Document):
    def validate(self) -> None:
        if self.payload_json:
            json.loads(self.payload_json)
        self.retry_count = self.retry_count or 0
        self.processing_status = self.processing_status or "Queued"
