from adaptive_erp.policy.evaluator import evaluate_action


def build_recommendation(target_doctype: str, target_name: str, company: str) -> dict:
    """Build a minimal recommendation payload for future persistence."""
    decision = evaluate_action(
        action_type="generic_follow_up",
        confidence=0.85,
        company=company,
        domain="Operations",
    )
    return {
        "company": company,
        "target_doctype": target_doctype,
        "target_name": target_name,
        "recommendation_type": "generic_follow_up",
        "rationale": "Scaffolded recommendation flow. Replace with retrieved business context.",
        "policy_mode": decision.mode,
        "policy_reason": decision.reason,
    }
