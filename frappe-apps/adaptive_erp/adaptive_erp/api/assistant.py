import json

from adaptive_erp.assistant.service import build_status_response

try:
    import frappe
except ImportError:  # pragma: no cover - local scaffolding without Frappe installed
    frappe = None


if frappe is not None:
    whitelist = frappe.whitelist
else:  # pragma: no cover - keeps local imports simple without Frappe installed
    def whitelist(*args, **kwargs):
        def decorator(fn):
            return fn
        return decorator


@whitelist(methods=["POST"])
def query_status(query: str, company: str) -> dict:
    """Placeholder entrypoint for assistant-driven status queries."""
    response = build_status_response(query=query, company=company)
    if frappe is not None:
        frappe.get_doc(
            {
                "doctype": "Assistant Query Log",
                "company": company,
                "query_text": query,
                "intent": response.get("intent"),
                "confidence": response.get("confidence"),
                "entities_json": json.dumps({"query": query}),
                "sources_json": json.dumps(response.get("sources", [])),
                "response_summary": response.get("answer"),
            }
        ).insert(ignore_permissions=True)
    return response
