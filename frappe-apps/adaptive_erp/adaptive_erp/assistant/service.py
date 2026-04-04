from __future__ import annotations

from datetime import datetime, timezone
import re
from typing import Protocol

from adaptive_erp.assistant.repository import (
    InvoiceStatus,
    OperationalAlertStatus,
    RecommendationStatus,
    TruckStatus,
    get_assistant_repository,
)

INVOICE_ID_TOKEN_PATTERN = re.compile(r"\b[A-Z0-9][A-Z0-9\-_\/]*\b", re.IGNORECASE)
TRUCK_ID_PATTERN = re.compile(r"\b(?:truck|vehicle)\s+([A-Z0-9\-_]+)\b", re.IGNORECASE)
TRIP_ID_PATTERN = re.compile(r"\btrip\s+([A-Z0-9\-_]+)\b", re.IGNORECASE)
DELIVERY_ID_PATTERN = re.compile(r"\b(?:delivery|note)\s+([A-Z0-9\-_]+)\b", re.IGNORECASE)


class AssistantRepository(Protocol):
    def get_invoice_status(self, company: str, invoice_id: str) -> InvoiceStatus | None:
        ...

    def get_truck_status(
        self,
        company: str,
        vehicle_id: str | None = None,
        trip_id: str | None = None,
    ) -> TruckStatus | None:
        ...

    def get_open_operational_alerts(self, company: str) -> list[OperationalAlertStatus]:
        ...

    def get_open_recommendations(self, company: str) -> list[RecommendationStatus]:
        ...

    def get_delivery_blocker(self, company: str, delivery_reference: str | None = None, trip_id: str | None = None) -> dict | None:
        ...


def classify_intent(query: str) -> str:
    lowered = query.lower()
    if "alert" in lowered or "exception" in lowered:
        return "operational_alerts"
    if ("delivery" in lowered or "trip" in lowered) and ("block" in lowered or "delay" in lowered):
        return "delivery_blocker"
    if "invoice" in lowered and ("why" in lowered or "block" in lowered or "delay" in lowered):
        return "invoice_blocker"
    if "invoice" in lowered:
        return "invoice_status"
    if "truck" in lowered or "vehicle" in lowered or "trip" in lowered:
        return "truck_status"
    return "general_status"


def build_status_response(query: str, company: str, repository: AssistantRepository | None = None) -> dict:
    repository = repository or get_assistant_repository()
    intent = classify_intent(query)

    if intent in {"invoice_status", "invoice_blocker"}:
        invoice_id = _extract_invoice_id(query)
        if not invoice_id:
            return _missing_entity_response(company, query, intent, "invoice id")
        invoice = repository.get_invoice_status(company=company, invoice_id=invoice_id)
        if not invoice:
            return _not_found_response(company, query, intent, invoice_id)
        return _build_invoice_response(query, intent, invoice)

    if intent == "truck_status":
        vehicle_id, trip_id = _extract_truck_identifier(query)
        if not vehicle_id and not trip_id:
            return _missing_entity_response(company, query, intent, "truck or trip identifier")
        truck = repository.get_truck_status(company=company, vehicle_id=vehicle_id, trip_id=trip_id)
        if not truck:
            return _not_found_response(company, query, intent, vehicle_id or trip_id or "truck")
        return _build_truck_response(query, truck)

    if intent == "delivery_blocker":
        delivery_reference, trip_id = _extract_delivery_identifier(query)
        if not delivery_reference and not trip_id:
            return _missing_entity_response(company, query, intent, "delivery or trip identifier")
        blocker = repository.get_delivery_blocker(company=company, delivery_reference=delivery_reference, trip_id=trip_id)
        if not blocker:
            return _not_found_response(company, query, intent, delivery_reference or trip_id or "delivery")
        return _build_delivery_blocker_response(company, query, blocker)

    if intent == "operational_alerts":
        alerts = repository.get_open_operational_alerts(company=company)
        recommendations = repository.get_open_recommendations(company=company)
        return _build_operational_alerts_response(company, query, alerts, recommendations)

    return {
        "company": company,
        "intent": intent,
        "query": query,
        "answer": "Assistant intent was not recognized yet. Expand retrieval and entity resolution next.",
        "sources": [],
        "next_actions": [],
        "confidence": 0.2,
    }


def _extract_invoice_id(query: str) -> str | None:
    for token in INVOICE_ID_TOKEN_PATTERN.findall(query):
        normalized = token.upper().strip("?.!,")
        if "INV" in normalized and any(char.isdigit() for char in normalized):
            return normalized
    return None


def _extract_truck_identifier(query: str) -> tuple[str | None, str | None]:
    truck_match = TRUCK_ID_PATTERN.search(query)
    trip_match = TRIP_ID_PATTERN.search(query)
    vehicle_id = truck_match.group(1).upper() if truck_match else None
    trip_id = trip_match.group(1).upper() if trip_match else None
    return vehicle_id, trip_id


def _extract_delivery_identifier(query: str) -> tuple[str | None, str | None]:
    delivery_match = DELIVERY_ID_PATTERN.search(query)
    trip_match = TRIP_ID_PATTERN.search(query)
    delivery_reference = delivery_match.group(1).upper() if delivery_match else None
    trip_id = trip_match.group(1).upper() if trip_match else None
    return delivery_reference, trip_id


def _build_invoice_response(query: str, intent: str, invoice: InvoiceStatus) -> dict:
    status_text = invoice.status.lower()
    payment_text = invoice.payment_status.lower()
    if status_text == payment_text:
        answer = (
            f"Invoice {invoice.invoice_id} for {invoice.customer} is {payment_text} "
            f"for {invoice.currency} {invoice.amount:,.2f}."
        )
    else:
        answer = (
            f"Invoice {invoice.invoice_id} for {invoice.customer} is {status_text} and "
            f"{payment_text} for {invoice.currency} {invoice.amount:,.2f}."
        )

    reason = None
    next_actions: list[str] = []
    if invoice.blockers:
        reason = " ".join(invoice.blockers)
        next_actions.append("Review delivery confirmation and clear invoice blockers.")
    if intent == "invoice_blocker" and not reason:
        reason = "No active blocker is recorded for this invoice."

    return {
        "company": invoice.company,
        "intent": intent,
        "query": query,
        "answer": answer,
        "reason": reason,
        "sources": _invoice_sources(invoice),
        "next_actions": next_actions,
        "confidence": 0.85,
    }


def _build_truck_response(query: str, truck: TruckStatus) -> dict:
    freshness_seconds = _freshness_seconds(truck.event_time)
    freshness_note = (
        f"Latest update is {freshness_seconds} seconds old."
        if freshness_seconds is not None
        else "No event timestamp is available."
    )
    answer = (
        f"Truck {truck.vehicle_id} is {truck.status.lower()}."
        f" {truck.location_text or 'No location text is available.'}"
    )
    reason = (
        f"Trip {truck.delivery_trip or 'not linked'} is heading to {truck.next_stop or 'an unknown next stop'}."
        f" Update source: {truck.update_source}. {freshness_note}"
    )
    if truck.delay_reason:
        reason += f" Delay reason: {truck.delay_reason}"

    next_actions: list[str] = []
    if truck.update_source.lower() == "manual":
        next_actions.append("Add telematics or update Trip Status Update records more frequently for higher confidence.")
    if truck.eta:
        next_actions.append(f"Review ETA {truck.eta} against customer commitments.")

    return {
        "company": truck.company,
        "intent": "truck_status",
        "query": query,
        "answer": answer,
        "reason": reason,
        "sources": _truck_sources(truck),
        "next_actions": next_actions,
        "confidence": 0.7 if truck.update_source.lower() == "manual" else 0.9,
        "freshness_seconds": freshness_seconds,
    }


def _build_delivery_blocker_response(company: str, query: str, blocker: dict) -> dict:
    alert_reasons = [row["reason"] for row in blocker.get("alerts", []) if row.get("reason")]
    next_actions = [row["recommended_action"] for row in blocker.get("alerts", []) if row.get("recommended_action")]
    recommendation_actions = [row["rationale"] for row in blocker.get("recommendations", []) if row.get("rationale")]
    sources = []
    for row in blocker.get("alerts", []):
        if row.get("related_doctype") and row.get("related_name"):
            sources.append({"doctype": row["related_doctype"], "name": row["related_name"]})
        sources.append({"doctype": "Operational Alert", "name": row["name"]})
    for row in blocker.get("recommendations", []):
        sources.append({"doctype": "Recommendation", "name": row["name"]})
    return {
        "company": company,
        "intent": "delivery_blocker",
        "query": query,
        "answer": alert_reasons[0] if alert_reasons else "A delivery exception is open and needs review.",
        "reason": " ".join(alert_reasons[1:] + recommendation_actions).strip() or None,
        "sources": sources,
        "next_actions": next_actions,
        "confidence": 0.86,
    }


def _build_operational_alerts_response(
    company: str,
    query: str,
    alerts: list[OperationalAlertStatus],
    recommendations: list[RecommendationStatus],
) -> dict:
    if not alerts and not recommendations:
        return {
            "company": company,
            "intent": "operational_alerts",
            "query": query,
            "answer": "No open operational alerts or recommendations are recorded right now.",
            "sources": [],
            "next_actions": [],
            "confidence": 0.8,
        }
    alert_summary = "; ".join(
        f"{alert.alert_type} on {alert.related_doctype or 'record'} {alert.related_name or ''}".strip()
        for alert in alerts[:3]
    )
    next_actions = [alert.recommended_action for alert in alerts if alert.recommended_action]
    next_actions.extend(
        f"{recommendation.recommendation_type} for {recommendation.target_doctype} {recommendation.target_name}"
        for recommendation in recommendations[:3]
    )
    sources = [{"doctype": "Operational Alert", "name": alert.name} for alert in alerts[:3]]
    sources.extend({"doctype": "Recommendation", "name": recommendation.name} for recommendation in recommendations[:3])
    return {
        "company": company,
        "intent": "operational_alerts",
        "query": query,
        "answer": f"There are {len(alerts)} open operational alerts and {len(recommendations)} active recommendations. {alert_summary}",
        "reason": alerts[0].reason if alerts else None,
        "sources": sources,
        "next_actions": next_actions[:5],
        "confidence": 0.84,
    }


def _invoice_sources(invoice: InvoiceStatus) -> list[dict]:
    sources = [{"doctype": "Sales Invoice", "name": invoice.invoice_id}]
    if invoice.related_sales_order:
        sources.append({"doctype": "Sales Order", "name": invoice.related_sales_order})
    if invoice.related_delivery_note:
        sources.append({"doctype": "Delivery Note", "name": invoice.related_delivery_note})
    for payment_entry in invoice.related_payment_entries:
        sources.append({"doctype": "Payment Entry", "name": payment_entry})
    for alert_name in invoice.related_alerts:
        sources.append({"doctype": "Operational Alert", "name": alert_name})
    for recommendation_name in invoice.related_recommendations:
        sources.append({"doctype": "Recommendation", "name": recommendation_name})
    return sources


def _truck_sources(truck: TruckStatus) -> list[dict]:
    sources = [{"doctype": "Trip Status Update", "name": truck.vehicle_id}]
    if truck.delivery_trip:
        sources.append({"doctype": "Delivery Trip", "name": truck.delivery_trip})
    return sources


def _missing_entity_response(company: str, query: str, intent: str, missing: str) -> dict:
    return {
        "company": company,
        "intent": intent,
        "query": query,
        "answer": f"I need a {missing} to answer this request reliably.",
        "sources": [],
        "next_actions": [],
        "confidence": 0.1,
    }


def _not_found_response(company: str, query: str, intent: str, entity: str) -> dict:
    return {
        "company": company,
        "intent": intent,
        "query": query,
        "answer": f"No record was found for {entity} in the current company scope.",
        "sources": [],
        "next_actions": [],
        "confidence": 0.15,
    }


def _freshness_seconds(event_time: str | None) -> int | None:
    if not event_time:
        return None
    observed = datetime.fromisoformat(event_time.replace("Z", "+00:00"))
    if observed.tzinfo is None:
        observed = observed.replace(tzinfo=timezone.utc)
    current = datetime.now(timezone.utc)
    return max(int((current - observed).total_seconds()), 0)
