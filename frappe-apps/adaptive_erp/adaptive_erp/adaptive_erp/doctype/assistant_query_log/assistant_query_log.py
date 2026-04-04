from __future__ import annotations

import json

from frappe.model.document import Document


class AssistantQueryLog(Document):
    def validate(self) -> None:
        if self.entities_json:
            json.loads(self.entities_json)
        if self.sources_json:
            json.loads(self.sources_json)
