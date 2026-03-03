# ── Stage 1: Builder ──────────────────────────────────────────────
FROM python:3.11-slim AS builder

WORKDIR /build

COPY requirements.txt .
RUN pip install --no-cache-dir --prefix=/install -r requirements.txt


# ── Stage 2: Runtime ──────────────────────────────────────────────
FROM python:3.11-slim

# Create a non-root user — never run as root in production
RUN groupadd --gid 1001 aiuser \
 && useradd --uid 1001 --gid aiuser --shell /bin/bash --create-home aiuser

WORKDIR /app

# Copy installed packages from builder
COPY --from=builder /install /usr/local

# Copy application code and set ownership
COPY --chown=aiuser:aiuser app/   ./app/
COPY --chown=aiuser:aiuser utils/ ./utils/

# Drop root privileges
USER aiuser

EXPOSE 8000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
