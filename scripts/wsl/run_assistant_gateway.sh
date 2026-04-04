#!/usr/bin/env bash
set -euo pipefail

PROJECT_ROOT="/mnt/c/Users/Aaron/Desktop/proj"
BENCH_ROOT="${BENCH_ROOT:-$HOME/adaptive-erp-bench}"
SITE_NAME="${SITE_NAME:-pilot.localhost}"
DEFAULT_COMPANY="${DEFAULT_COMPANY:-Areda Pilot LLC}"

cd "$BENCH_ROOT"

./env/bin/pip install -r "$PROJECT_ROOT/services/requirements.local.txt"

export DEFAULT_COMPANY
export SITE_NAME

exec ./env/bin/python -m uvicorn app.main:app \
  --app-dir "$PROJECT_ROOT/services/assistant-gateway" \
  --host 0.0.0.0 \
  --port 8000 \
  --reload
