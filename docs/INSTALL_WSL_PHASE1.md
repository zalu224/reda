# Install Adaptive ERP in WSL

## Status
- Created: 2026-03-23
- Last Edited: 2026-03-23
- Finished On: TBD
- State: Active

## Purpose
Provide the supported local installation path for ERPNext/Frappe and the `adaptive_erp` app during Phase 1.

## Why WSL
- Bench is not installed on native Windows in this workspace.
- Frappe/ERPNext is significantly more practical on Ubuntu under WSL2 than on native Windows.
- WSL Ubuntu is available on this machine.

## Current Blocker
The WSL environment requires an interactive `sudo` password to install system packages such as Node.js, Redis, and MariaDB. That means the full ERPNext install cannot be completed from this non-interactive shell alone.

The Ubuntu environment also enforces PEP 668 for system Python, so `pip install --user frappe-bench` is not the right path there. The bootstrap script now uses `uv tool install frappe-bench`, which matches current Frappe installation guidance.

Bench local app mounting can still fail when the mounted path is not treated as a standalone git repository. The bootstrap script now uses the more reliable local-development pattern:
- symlink the local app into `apps/`
- install it editable inside the bench virtual environment
- ensure the app is listed in `sites/apps.txt`
- run `bench --site ... install-app adaptive_erp`

Ubuntu MariaDB commonly defaults to socket authentication for `root`, while Bench uses password authentication through PyMySQL. The bootstrap script now sets the MariaDB root password explicitly before `bench new-site`.

## Supported Path
Use the script at:
- `scripts/wsl/bootstrap_phase1_erp.sh`

Run it inside WSL Ubuntu after reviewing the default passwords and site name.

## Expected Result
After a successful run:
- Bench is installed in WSL
- ERPNext is added to the bench
- the local app from this workspace is added to the bench
- a pilot site exists
- `adaptive_erp` is installable on that site

## After Installation
1. start the bench
2. log into the pilot site
3. verify the custom DocTypes exist
4. submit a Sales Invoice and confirm an Outbox Event is created
5. create a Trip Status Update and verify truck status lookup data exists
