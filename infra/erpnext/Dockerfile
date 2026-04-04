ARG ERPNEXT_VERSION=v16.12.0
FROM frappe/erpnext:${ERPNEXT_VERSION}

USER root

COPY frappe-apps/adaptive_erp /home/frappe/frappe-bench/apps/adaptive_erp
RUN chown -R frappe:frappe /home/frappe/frappe-bench/apps/adaptive_erp

USER frappe

RUN /home/frappe/frappe-bench/env/bin/pip install --no-cache-dir -e /home/frappe/frappe-bench/apps/adaptive_erp
