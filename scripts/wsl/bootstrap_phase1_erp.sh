#!/usr/bin/env bash

set -euo pipefail

WORKSPACE_PATH="${WORKSPACE_PATH:-/mnt/c/Users/Aaron/Desktop/proj}"
APP_PATH="${APP_PATH:-$WORKSPACE_PATH/frappe-apps/adaptive_erp}"
APP_NAME="${APP_NAME:-adaptive_erp}"
BENCH_ROOT="${BENCH_ROOT:-$HOME/adaptive-erp-bench}"
FRAPPE_BRANCH="${FRAPPE_BRANCH:-version-15}"
SITE_NAME="${SITE_NAME:-pilot.localhost}"
DB_ROOT_PASSWORD="${DB_ROOT_PASSWORD:-admin}"
ADMIN_PASSWORD="${ADMIN_PASSWORD:-admin}"

echo "Adaptive ERP Phase 1 bootstrap"
echo "Workspace: $WORKSPACE_PATH"
echo "Bench root: $BENCH_ROOT"
echo "Site name: $SITE_NAME"
echo "Local app path: $APP_PATH"

sudo service mariadb start || true
sudo service redis-server start || true

sudo apt-get update
sudo apt-get install -y \
  git \
  curl \
  python3-dev \
  python3-pip \
  python3-venv \
  redis-server \
  mariadb-server \
  mariadb-client \
  xvfb \
  libfontconfig \
  wkhtmltopdf

if ! command -v node >/dev/null 2>&1; then
  curl -fsSL https://deb.nodesource.com/setup_18.x | sudo -E bash -
  sudo apt-get install -y nodejs
fi

if ! command -v yarn >/dev/null 2>&1; then
  sudo npm install -g yarn
fi

if ! command -v uv >/dev/null 2>&1; then
  curl -LsSf https://astral.sh/uv/install.sh | sh
fi

export PATH="$HOME/.local/bin:$HOME/.cargo/bin:$PATH"

if ! command -v bench >/dev/null 2>&1; then
  uv tool install frappe-bench
fi

if [ ! -d "$BENCH_ROOT" ]; then
  bench init --frappe-branch "$FRAPPE_BRANCH" "$BENCH_ROOT"
fi

cd "$BENCH_ROOT"

if [ ! -d "apps/erpnext" ]; then
  bench get-app --branch "$FRAPPE_BRANCH" erpnext
fi

if [ ! -e "apps/$APP_NAME" ]; then
  ln -s "$APP_PATH" "apps/$APP_NAME"
fi

touch sites/apps.txt
python3 - <<'PY'
from pathlib import Path

apps_path = Path("sites/apps.txt")
existing = [line.strip() for line in apps_path.read_text().splitlines() if line.strip()]
required = ["frappe", "erpnext", "adaptive_erp"]
merged = []
for app in required + existing:
    if app not in merged:
        merged.append(app)
apps_path.write_text("\n".join(merged) + "\n")
PY

./env/bin/pip install -e "apps/$APP_NAME"

sudo mariadb -u root <<SQL
ALTER USER 'root'@'localhost' IDENTIFIED BY '${DB_ROOT_PASSWORD}';
FLUSH PRIVILEGES;
SQL

if [ ! -d "sites/$SITE_NAME" ]; then
  bench new-site "$SITE_NAME" \
    --mariadb-root-password "$DB_ROOT_PASSWORD" \
    --admin-password "$ADMIN_PASSWORD"
fi

bash "$WORKSPACE_PATH/scripts/wsl/fix_site_db_user.sh"

bench --site "$SITE_NAME" install-app erpnext
bench --site "$SITE_NAME" install-app "$APP_NAME"
bench use "$SITE_NAME"

echo "Phase 1 bootstrap complete."
echo "Next:"
echo "  cd $BENCH_ROOT"
echo "  bench start"
