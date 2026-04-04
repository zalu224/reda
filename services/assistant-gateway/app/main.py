from __future__ import annotations

import ipaddress
import os
from contextlib import contextmanager
from typing import Any

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import requests

from app.config import Settings

try:
    import frappe
except ImportError:  # pragma: no cover - package not installed into interpreter yet
    frappe = None

try:
    from adaptive_erp.assistant.service import build_status_response
except ImportError:  # pragma: no cover - package not installed into interpreter yet
    build_status_response = None


class AssistantQuery(BaseModel):
    query: str
    company: str


settings = Settings()
app = FastAPI(title="Areda Assistant Gateway", version="0.1.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def normalize_ip(value: str | None) -> str:
    if not value:
        return ""
    if value.startswith("::ffff:"):
        return value[7:]
    return value


AUTHORIZED_IPS = {normalize_ip(ip) for ip in settings.authorized_ips}
AUTHORIZED_NETWORKS = tuple(
    ipaddress.ip_network(network, strict=False) for network in settings.authorized_networks
)


@contextmanager
def frappe_site():
    if frappe is None:
        yield
        return

    sites_path = os.path.join(settings.bench_root, "sites")
    os.chdir(sites_path)
    frappe.init(site=settings.site_name, sites_path=sites_path)
    frappe.connect()
    try:
        yield
    finally:
        frappe.destroy()


def is_authorized_client(ip: str) -> bool:
    normalized = normalize_ip(ip)
    if normalized in AUTHORIZED_IPS:
        return True

    try:
        address = ipaddress.ip_address(normalized)
    except ValueError:
        return False

    return any(address in network for network in AUTHORIZED_NETWORKS)


@app.middleware("http")
async def ip_allowlist_middleware(request: Request, call_next):
    client_ip = normalize_ip(request.client.host if request.client else None)
    if not is_authorized_client(client_ip):
        return JSONResponse(
            status_code=403,
            content={
                "detail": f"{settings.app_name} only allows requests from authorized business IPs.",
                "client_ip": client_ip,
            },
        )
    return await call_next(request)


@app.get("/health")
def healthcheck() -> dict:
    return {
        "service": settings.service_name,
        "environment": settings.environment,
        "status": "ok",
        "erp_base_url": settings.erp_base_url,
        "erp_site_name": settings.erp_site_name,
    }


def call_erp_assistant_api(query: str, company: str) -> dict[str, Any]:
    if not settings.erp_api_password:
        raise RuntimeError("ERP_API_PASSWORD is not configured for assistant-gateway.")

    session = requests.Session()
    session.headers.update({"Host": settings.erp_site_name})

    login_response = session.post(
        f"{settings.erp_base_url}/api/method/login",
        data={"usr": settings.erp_api_user, "pwd": settings.erp_api_password},
        timeout=30,
    )
    login_response.raise_for_status()

    response = session.post(
        f"{settings.erp_base_url}/api/method/adaptive_erp.api.assistant.query_status",
        data={"query": query, "company": company},
        timeout=30,
    )
    response.raise_for_status()
    payload = response.json()
    return payload.get("message", payload)


@app.post("/api/v1/assistant/query")
def assistant_query(payload: AssistantQuery) -> dict:
    try:
        return call_erp_assistant_api(query=payload.query, company=payload.company)
    except Exception as error:
        if build_status_response is None:
            return {
                "company": payload.company,
                "query": payload.query,
                "answer": f"ERP assistant call failed and no local fallback is available: {error}",
                "sources": [],
                "next_actions": [],
                "confidence": 0.0,
            }
        with frappe_site():
            response = build_status_response(query=payload.query, company=payload.company)
        response["gateway_fallback"] = True
        response["gateway_error"] = str(error)
        return response
