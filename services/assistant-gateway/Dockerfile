FROM python:3.12-slim

WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

COPY services/requirements.local.txt /tmp/requirements.local.txt
RUN pip install --no-cache-dir -r /tmp/requirements.local.txt

COPY frappe-apps/adaptive_erp /opt/adaptive_erp
RUN pip install --no-cache-dir /opt/adaptive_erp

COPY services/assistant-gateway /app

EXPOSE 8000

CMD ["python", "-m", "uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
