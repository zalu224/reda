from __future__ import annotations

from frappe.utils import getdate, nowdate

import frappe

from adaptive_erp.policy.evaluator import evaluate_action


def sync_operational_records(company: str) -> dict[str, list[str]]:
    created_alerts: list[str] = []
    created_recommendations: list[str] = []

    for invoice in frappe.get_all(
        "Sales Invoice",
        filters={"company": company, "docstatus": 1},
        fields=["name", "customer", "outstanding_amount", "due_date", "grand_total", "currency"],
    ):
        due_date = getdate(invoice.due_date) if invoice.due_date else None
        outstanding_amount = float(invoice.outstanding_amount or 0)
        if due_date and due_date < getdate(nowdate()) and outstanding_amount > 0:
            alert = _ensure_operational_alert(
                company=company,
                alert_type="overdue_invoice",
                severity="High" if outstanding_amount >= 5000 else "Medium",
                related_doctype="Sales Invoice",
                related_name=invoice.name,
                reason=(
                    f"Invoice {invoice.name} for {invoice.customer} is overdue with "
                    f"{invoice.currency} {outstanding_amount:,.2f} still outstanding."
                ),
                recommended_action="Review AR follow-up and contact the customer using the draft-first reminder workflow.",
            )
            recommendation = _ensure_recommendation(
                company=company,
                recommendation_type="ar_follow_up",
                target_doctype="Sales Invoice",
                target_name=invoice.name,
                confidence=0.88,
                policy_action_type="reminder_draft",
                rationale=(
                    f"Invoice {invoice.name} is overdue and unpaid. A draft follow-up is appropriate before escalation."
                ),
                expected_impact="Reduce days sales outstanding and keep AR follow-up visible to the finance team.",
            )
            created_alerts.append(alert)
            created_recommendations.append(recommendation)

    for trip_update in frappe.get_all(
        "Trip Status Update",
        filters={"company": company},
        fields=["name", "delivery_trip", "vehicle_id", "status", "delay_reason", "next_stop"],
        order_by="event_time desc, modified desc",
    ):
        if trip_update.status != "Delayed" and not trip_update.delay_reason:
            continue
        target_doctype = "Delivery Trip" if trip_update.delivery_trip else "Trip Status Update"
        target_name = trip_update.delivery_trip or trip_update.name
        alert = _ensure_operational_alert(
            company=company,
            alert_type="delivery_delay",
            severity="High",
            related_doctype=target_doctype,
            related_name=target_name,
            reason=(
                f"Truck {trip_update.vehicle_id} has a delivery delay. "
                f"{trip_update.delay_reason or 'Dispatcher marked this trip as delayed.'}"
            ),
            recommended_action="Review ETA impact, notify affected customer contacts, and update the dispatcher status note.",
        )
        recommendation = _ensure_recommendation(
            company=company,
            recommendation_type="delivery_delay_follow_up",
            target_doctype=target_doctype,
            target_name=target_name,
            confidence=0.82,
            policy_action_type="delay_alert",
            rationale=(
                f"Trip {target_name} has an active delay condition. The dispatcher should review ETA and outbound customer communication."
            ),
            expected_impact="Improve visibility on delivery exceptions and reduce missed customer commitments.",
        )
        created_alerts.append(alert)
        created_recommendations.append(recommendation)

    frappe.db.commit()
    return {
        "alerts": created_alerts,
        "recommendations": created_recommendations,
    }


def _ensure_operational_alert(
    *,
    company: str,
    alert_type: str,
    severity: str,
    related_doctype: str,
    related_name: str,
    reason: str,
    recommended_action: str,
) -> str:
    existing = frappe.get_all(
        "Operational Alert",
        filters={
            "company": company,
            "alert_type": alert_type,
            "related_doctype": related_doctype,
            "related_name": related_name,
            "status": ["!=", "Resolved"],
        },
        fields=["name"],
        limit=1,
    )
    if existing:
        doc = frappe.get_doc("Operational Alert", existing[0].name)
        doc.severity = severity
        doc.reason = reason
        doc.recommended_action = recommended_action
        doc.status = doc.status or "Open"
        doc.save(ignore_permissions=True)
        return doc.name

    doc = frappe.get_doc(
        {
            "doctype": "Operational Alert",
            "company": company,
            "alert_type": alert_type,
            "severity": severity,
            "related_doctype": related_doctype,
            "related_name": related_name,
            "reason": reason,
            "recommended_action": recommended_action,
            "status": "Open",
        }
    )
    doc.insert(ignore_permissions=True)
    return doc.name


def _ensure_recommendation(
    *,
    company: str,
    recommendation_type: str,
    target_doctype: str,
    target_name: str,
    confidence: float,
    policy_action_type: str,
    rationale: str,
    expected_impact: str,
) -> str:
    existing = frappe.get_all(
        "Recommendation",
        filters={
            "company": company,
            "recommendation_type": recommendation_type,
            "target_doctype": target_doctype,
            "target_name": target_name,
            "status": ["in", ["Open", "Approved"]],
        },
        fields=["name"],
        limit=1,
    )
    decision = evaluate_action(
        action_type=policy_action_type,
        confidence=confidence,
        amount=_target_amount(target_doctype, target_name),
        company=company,
        domain=_domain_for_action(policy_action_type),
    )
    if existing:
        doc = frappe.get_doc("Recommendation", existing[0].name)
        doc.confidence = confidence
        doc.policy_mode = decision.mode
        doc.policy_reason = decision.reason
        doc.rationale = rationale
        doc.expected_impact = expected_impact
        doc.save(ignore_permissions=True)
        return doc.name

    doc = frappe.get_doc(
        {
            "doctype": "Recommendation",
            "company": company,
            "recommendation_type": recommendation_type,
            "target_doctype": target_doctype,
            "target_name": target_name,
            "status": "Open",
            "confidence": confidence,
            "policy_mode": decision.mode,
            "policy_reason": decision.reason,
            "rationale": rationale,
            "expected_impact": expected_impact,
        }
    )
    doc.insert(ignore_permissions=True)
    return doc.name


def _target_amount(target_doctype: str, target_name: str) -> float | None:
    if target_doctype != "Sales Invoice":
        return None
    return float(frappe.db.get_value("Sales Invoice", target_name, "outstanding_amount") or 0)


def _domain_for_action(action_type: str) -> str:
    if action_type == "reminder_draft":
        return "AR"
    if action_type == "delay_alert":
        return "Logistics"
    return "Operations"
