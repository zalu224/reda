from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import datetime, timezone


@dataclass
class TruckStatusSignal:
    company: str
    vehicle_id: str
    status: str
    update_source: str
    event_time: str
    delivery_trip: str | None = None
    location_text: str | None = None
    next_stop: str | None = None
    eta: str | None = None
    delay_reason: str | None = None


def build_manual_trip_signal(
    company: str,
    vehicle_id: str,
    status: str,
    delivery_trip: str | None = None,
    location_text: str | None = None,
    next_stop: str | None = None,
    eta: str | None = None,
    delay_reason: str | None = None,
) -> dict:
    signal = TruckStatusSignal(
        company=company,
        vehicle_id=vehicle_id,
        status=status,
        update_source="Manual",
        event_time=datetime.now(timezone.utc).isoformat(),
        delivery_trip=delivery_trip,
        location_text=location_text,
        next_stop=next_stop,
        eta=eta,
        delay_reason=delay_reason,
    )
    return asdict(signal)


def build_gps_event(signal: TruckStatusSignal) -> dict:
    return {
        "event_type": "gps.location_received",
        "source": "integration-service",
        "occurred_at": signal.event_time,
        "entity": {
            "doctype": "Vehicle",
            "name": signal.vehicle_id,
        },
        "payload": asdict(signal),
    }
