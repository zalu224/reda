from adaptive_erp.recommendations.service import build_recommendation

try:
    import frappe
except ImportError:  # pragma: no cover - local scaffolding without Frappe installed
    frappe = None


def create_recommendation(target_doctype: str, target_name: str, company: str) -> dict:
    """Placeholder entrypoint for recommendation generation."""
    recommendation = build_recommendation(
        target_doctype=target_doctype,
        target_name=target_name,
        company=company,
    )
    if frappe is not None:
        frappe.get_doc(
            {
                "doctype": "Recommendation",
                "company": company,
                "recommendation_type": recommendation["recommendation_type"],
                "target_doctype": target_doctype,
                "target_name": target_name,
                "policy_mode": recommendation["policy_mode"],
                "policy_reason": recommendation["policy_reason"],
                "rationale": recommendation["rationale"],
            }
        ).insert(ignore_permissions=True)
    return recommendation
