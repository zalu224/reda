from __future__ import annotations

from dataclasses import dataclass, field

try:
    import frappe
except ImportError:  # pragma: no cover - local scaffolding without Frappe installed
    frappe = None


@dataclass
class InvoiceStatus:
    invoice_id: str
    company: str
    customer: str
    status: str
    payment_status: str
    amount: float
    currency: str = "USD"
    blockers: list[str] = field(default_factory=list)
    related_delivery_note: str | None = None
    related_sales_order: str | None = None
    related_payment_entries: list[str] = field(default_factory=list)
    related_alerts: list[str] = field(default_factory=list)
    related_recommendations: list[str] = field(default_factory=list)


@dataclass
class TruckStatus:
    vehicle_id: str
    company: str
    status: str
    delivery_trip: str | None = None
    location_text: str | None = None
    next_stop: str | None = None
    eta: str | None = None
    delay_reason: str | None = None
    update_source: str = "Manual"
    event_time: str | None = None


@dataclass
class OperationalAlertStatus:
    name: str
    company: str
    alert_type: str
    severity: str
    related_doctype: str | None = None
    related_name: str | None = None
    reason: str | None = None
    recommended_action: str | None = None
    status: str = "Open"


@dataclass
class RecommendationStatus:
    name: str
    company: str
    recommendation_type: str
    target_doctype: str
    target_name: str
    status: str
    confidence: float | None = None
    policy_mode: str | None = None
    rationale: str | None = None


class DemoAssistantRepository:
    """Temporary repository to exercise assistant flows before ERP integration exists."""

    def __init__(self) -> None:
        self._invoices = {
            ("Pilot Company", "INV-2026-00412"): InvoiceStatus(
                invoice_id="INV-2026-00412",
                company="Pilot Company",
                customer="Acme Corp",
                status="Submitted",
                payment_status="Unpaid",
                amount=10550.25,
                blockers=["Customer delivery confirmation is still pending."],
                related_delivery_note="DN-2026-00291",
                related_sales_order="SO-2026-00118",
            )
        }
        self._trucks = {
            ("Pilot Company", "17"): TruckStatus(
                vehicle_id="17",
                company="Pilot Company",
                status="In Transit",
                delivery_trip="TRIP-2026-00091",
                location_text="Manual update: east of Bakersfield on CA-58",
                next_stop="Acme Receiving Dock",
                eta="2026-03-20T17:15:00Z",
                delay_reason="Traffic slowdown reported by dispatcher.",
                update_source="Manual",
                event_time="2026-03-20T16:20:00Z",
            )
        }

    def get_invoice_status(self, company: str, invoice_id: str) -> InvoiceStatus | None:
        return self._invoices.get((company, invoice_id))

    def get_truck_status(self, company: str, vehicle_id: str | None = None, trip_id: str | None = None) -> TruckStatus | None:
        if vehicle_id:
            return self._trucks.get((company, vehicle_id))
        if trip_id:
            for (_, _vehicle_id), status in self._trucks.items():
                if status.company == company and status.delivery_trip == trip_id:
                    return status
        return None


class FrappeAssistantRepository:
    """ERP-aware repository for live assistant lookups once the app is installed."""

    def get_invoice_status(self, company: str, invoice_id: str) -> InvoiceStatus | None:
        if frappe is None or not frappe.db.exists("Sales Invoice", invoice_id):
            return None

        invoice = frappe.get_doc("Sales Invoice", invoice_id)
        if company and getattr(invoice, "company", None) != company:
            return None

        related_sales_order = next((row.sales_order for row in invoice.items if getattr(row, "sales_order", None)), None)
        related_delivery_note = next((row.delivery_note for row in invoice.items if getattr(row, "delivery_note", None)), None)
        payment_entries = [
            reference.parent
            for reference in frappe.get_all(
                "Payment Entry Reference",
                filters={
                    "reference_doctype": "Sales Invoice",
                    "reference_name": invoice.name,
                    "docstatus": 1,
                },
                fields=["parent"],
                order_by="modified desc",
            )
        ]
        related_alerts = [
            row.name
            for row in frappe.get_all(
                "Operational Alert",
                filters={
                    "company": company,
                    "related_doctype": "Sales Invoice",
                    "related_name": invoice.name,
                    "status": ["!=", "Resolved"],
                },
                fields=["name", "reason"],
                order_by="modified desc",
            )
        ]
        related_recommendations = [
            row.name
            for row in frappe.get_all(
                "Recommendation",
                filters={
                    "company": company,
                    "target_doctype": "Sales Invoice",
                    "target_name": invoice.name,
                    "status": ["in", ["Open", "Approved"]],
                },
                fields=["name"],
                order_by="modified desc",
            )
        ]
        alert_reasons = [
            row.reason
            for row in frappe.get_all(
                "Operational Alert",
                filters={
                    "company": company,
                    "related_doctype": "Sales Invoice",
                    "related_name": invoice.name,
                    "status": ["!=", "Resolved"],
                },
                fields=["reason"],
                order_by="modified desc",
            )
            if row.reason
        ]

        blockers: list[str] = []
        payment_status = _payment_status(invoice)
        if getattr(invoice, "docstatus", None) == 0:
            blockers.append("Invoice is still in draft.")
        if getattr(invoice, "delivery_confirmation_pending", None):
            blockers.append("Customer delivery confirmation is still pending.")
        if not related_delivery_note:
            blockers.append("No delivery reference is linked to this invoice yet.")
        if payment_entries and payment_status == "Partly Paid":
            blockers.append("Invoice is only partially settled.")
        blockers.extend(alert_reasons)

        return InvoiceStatus(
            invoice_id=invoice.name,
            company=invoice.company,
            customer=invoice.customer,
            status=getattr(invoice, "status", "Unknown"),
            payment_status=payment_status,
            amount=float(getattr(invoice, "grand_total", 0) or 0),
            currency=getattr(invoice, "currency", "USD"),
            blockers=blockers,
            related_delivery_note=related_delivery_note,
            related_sales_order=related_sales_order,
            related_payment_entries=payment_entries,
            related_alerts=related_alerts,
            related_recommendations=related_recommendations,
        )

    def get_truck_status(self, company: str, vehicle_id: str | None = None, trip_id: str | None = None) -> TruckStatus | None:
        if frappe is None:
            return None

        filters: dict[str, object] = {"company": company}
        if vehicle_id:
            filters["vehicle_id"] = vehicle_id
        if trip_id:
            filters["delivery_trip"] = trip_id

        results = frappe.get_all(
            "Trip Status Update",
            filters=filters,
            fields=[
                "name",
                "company",
                "vehicle_id",
                "delivery_trip",
                "status",
                "location_text",
                "next_stop",
                "eta",
                "delay_reason",
                "update_source",
                "event_time",
            ],
            order_by="event_time desc, modified desc",
            limit=1,
        )
        if not results:
            return None

        row = results[0]
        return TruckStatus(
            vehicle_id=row.vehicle_id,
            company=row.company,
            status=row.status,
            delivery_trip=row.delivery_trip,
            location_text=row.location_text,
            next_stop=row.next_stop,
            eta=str(row.eta) if row.eta else None,
            delay_reason=row.delay_reason,
            update_source=row.update_source or "Manual",
            event_time=str(row.event_time) if row.event_time else None,
        )

    def get_open_operational_alerts(self, company: str) -> list[OperationalAlertStatus]:
        if frappe is None:
            return []
        return [
            OperationalAlertStatus(
                name=row.name,
                company=row.company,
                alert_type=row.alert_type,
                severity=row.severity,
                related_doctype=row.related_doctype,
                related_name=row.related_name,
                reason=row.reason,
                recommended_action=row.recommended_action,
                status=row.status,
            )
            for row in frappe.get_all(
                "Operational Alert",
                filters={"company": company, "status": ["!=", "Resolved"]},
                fields=[
                    "company",
                    "name",
                    "alert_type",
                    "severity",
                    "related_doctype",
                    "related_name",
                    "reason",
                    "recommended_action",
                    "status",
                ],
                order_by="modified desc",
                limit=10,
            )
        ]

    def get_open_recommendations(self, company: str) -> list[RecommendationStatus]:
        if frappe is None:
            return []
        return [
            RecommendationStatus(
                name=row.name,
                company=row.company,
                recommendation_type=row.recommendation_type,
                target_doctype=row.target_doctype,
                target_name=row.target_name,
                status=row.status,
                confidence=float(row.confidence) if row.confidence is not None else None,
                policy_mode=row.policy_mode,
                rationale=row.rationale,
            )
            for row in frappe.get_all(
                "Recommendation",
                filters={"company": company, "status": ["in", ["Open", "Approved"]]},
                fields=[
                    "company",
                    "name",
                    "recommendation_type",
                    "target_doctype",
                    "target_name",
                    "status",
                    "confidence",
                    "policy_mode",
                    "rationale",
                ],
                order_by="modified desc",
                limit=10,
            )
        ]

    def get_delivery_blocker(self, company: str, delivery_reference: str | None = None, trip_id: str | None = None) -> dict | None:
        if frappe is None:
            return None
        filters = {"company": company, "status": ["!=", "Resolved"]}
        if delivery_reference:
            filters["related_name"] = ["in", [delivery_reference, trip_id] if trip_id else [delivery_reference]]
        elif trip_id:
            filters["related_name"] = trip_id

        alerts = frappe.get_all(
            "Operational Alert",
            filters=filters,
            fields=["name", "alert_type", "severity", "related_doctype", "related_name", "reason", "recommended_action"],
            order_by="modified desc",
            limit=5,
        )
        recommendations = frappe.get_all(
            "Recommendation",
            filters={
                "company": company,
                "status": ["in", ["Open", "Approved"]],
                "target_name": ["in", [delivery_reference, trip_id] if delivery_reference and trip_id else [delivery_reference or trip_id]],
            },
            fields=["name", "recommendation_type", "target_doctype", "target_name", "policy_mode", "rationale"],
            order_by="modified desc",
            limit=5,
        )
        if not alerts and not recommendations:
            return None
        return {"alerts": alerts, "recommendations": recommendations}


def get_assistant_repository():
    if frappe is not None:
        return FrappeAssistantRepository()
    return DemoAssistantRepository()


def _payment_status(invoice) -> str:
    outstanding_amount = float(getattr(invoice, "outstanding_amount", 0) or 0)
    if outstanding_amount <= 0:
        return "Paid"
    if outstanding_amount < float(getattr(invoice, "grand_total", 0) or 0):
        return "Partly Paid"
    return "Unpaid"
