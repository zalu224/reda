# assistant-gateway

This service is the user-facing orchestration layer for text-first and later voice-first assistant interactions.

## Responsibilities
- accept user queries
- resolve user identity and permissions
- route to retrieval and reasoning
- return grounded answers
- request actions through policy controls

## Runtime Recommendation
- backend framework: FastAPI
- local deployment: run on the same network as ERPNext and the central AI server
- bind to a private interface only and enforce `AUTHORIZED_IPS`
- keep browser access restricted with `ALLOWED_ORIGINS`

## Private Access Controls
- `AUTHORIZED_IPS` is a comma-separated allowlist of client IP addresses
- `ALLOWED_ORIGINS` is a comma-separated browser origin allowlist for CORS
- unauthorized requests receive HTTP `403`

Example local run:
```text
$env:APP_NAME="Areda"
$env:AUTHORIZED_IPS="127.0.0.1,::1,192.168.1.20"
$env:ALLOWED_ORIGINS="http://127.0.0.1:4180,http://localhost:4180"
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

## MVP Queries
- where is invoice X
- why is invoice X delayed
- where is truck Y
- what is blocking this delivery
