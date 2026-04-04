from dataclasses import dataclass

try:
    import frappe
except ImportError:  # pragma: no cover
    frappe = None


@dataclass
class PolicyDecision:
    mode: str
    reason: str


def evaluate_action(
    action_type: str,
    confidence: float,
    amount: float | None = None,
    company: str | None = None,
    domain: str | None = None,
) -> PolicyDecision:
    """Evaluate a policy using live Automation Policy rows when they exist."""
    live_policy = _match_live_policy(action_type=action_type, company=company, domain=domain)
    if live_policy:
        threshold = float(live_policy.confidence_threshold or 0)
        amount_threshold = float(live_policy.amount_threshold or 0)
        if threshold and confidence < threshold:
            return PolicyDecision(
                mode="Suggest",
                reason=f"Policy {live_policy.name} requires confidence >= {threshold:.2f}.",
            )
        if amount is not None and amount_threshold and amount > amount_threshold:
            return PolicyDecision(
                mode="Suggest",
                reason=f"Policy {live_policy.name} threshold is {amount_threshold:,.2f}; review required above that amount.",
            )
        return PolicyDecision(
            mode=live_policy.mode,
            reason=f"Matched Automation Policy {live_policy.name}.",
        )

    if action_type == "journal_entry_create":
        return PolicyDecision(mode="Forbidden", reason="GL-impacting actions require human control.")
    if confidence >= 0.9 and (amount is None or amount < 1000):
        return PolicyDecision(mode="Draft", reason="High-confidence low-risk action.")
    return PolicyDecision(mode="Suggest", reason="Default to review-first behavior.")


def _match_live_policy(action_type: str, company: str | None, domain: str | None):
    if frappe is None or not company:
        return None
    filters = {"company": company, "action_type": action_type, "active": 1}
    if domain:
        filters["domain"] = domain
    matches = frappe.get_all(
        "Automation Policy",
        filters=filters,
        fields=["name", "mode", "confidence_threshold", "amount_threshold"],
        order_by="modified desc",
        limit=1,
    )
    return matches[0] if matches else None
