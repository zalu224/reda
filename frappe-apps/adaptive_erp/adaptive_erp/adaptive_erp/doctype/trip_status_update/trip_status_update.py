from __future__ import annotations

from frappe.model.document import Document


class TripStatusUpdate(Document):
    def validate(self) -> None:
        if not self.vehicle_id and not self.delivery_trip:
            raise ValueError("Trip Status Update requires a vehicle_id or delivery_trip.")
        self.update_source = self.update_source or "Manual"
