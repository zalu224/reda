#!/usr/bin/env bash

set -euo pipefail

BENCH_ROOT="${BENCH_ROOT:-$HOME/adaptive-erp-bench}"
SITE_NAME="${SITE_NAME:-pilot.localhost}"
DB_ROOT_PASSWORD="${DB_ROOT_PASSWORD:-admin}"

cd "$BENCH_ROOT"

read_config_value() {
  local key="$1"
  python3 - <<PY
import json
from pathlib import Path

site_config = Path("sites") / "$SITE_NAME" / "site_config.json"
data = json.loads(site_config.read_text())
print(data["$key"])
PY
}

DB_NAME="$(read_config_value db_name)"
DB_PASSWORD="$(read_config_value db_password)"

echo "Fixing MariaDB user for site: $SITE_NAME"
echo "Database: $DB_NAME"

mariadb -u root -p"$DB_ROOT_PASSWORD" <<SQL
CREATE USER IF NOT EXISTS '$DB_NAME'@'localhost' IDENTIFIED BY '$DB_PASSWORD';
ALTER USER '$DB_NAME'@'localhost' IDENTIFIED BY '$DB_PASSWORD';
GRANT ALL PRIVILEGES ON \`$DB_NAME\`.* TO '$DB_NAME'@'localhost';
FLUSH PRIVILEGES;
SQL

echo "MariaDB site user repaired."
