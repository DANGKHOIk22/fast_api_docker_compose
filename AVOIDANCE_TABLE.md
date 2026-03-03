# Avoidance Table — Common FastAPI + Docker Pitfalls

| # | ❌ Fail | ✅ Solution Applied |
|---|---------|---------------------|
| 1 | **`FROM python:latest` base image** | Use `python:3.11-slim` (pinned version + minimal OS). Multi-stage build keeps final image lean. |
| 2 | **No `.dockerignore`** | Created `.dockerignore` excluding `.env`, `.env.*`, `__pycache__/`, `.git/`, `.venv/`, `*.pkl`, IDE folders. |
| 3 | **Hardcoded connection strings / passwords in source code or `docker-compose.yml`** | All secrets moved to `.env` (git-ignored). `docker-compose.yml` uses `env_file: ../.env`. App reads via `os.getenv()`. |
| 4 | **No PostgreSQL healthcheck** | Added `healthcheck` on `db` service (`pg_isready`) + `depends_on: condition: service_healthy` so API only starts after DB is accepting connections. |
| 5 | **All logic crammed into `main.py`** | Layered architecture: `routers/api.py` (HTTP), `services/core.py` (business logic), `database.py` (DB), `models/schemas.py` (contracts). `main.py` only wires components. |
| 6 | **No Pydantic validation on input/output** | `PredictionRequest` uses `Field(min_length=1, max_length=200)` + `@field_validator` enforcing exactly 8 numeric values. Bad input returns **HTTP 422** with a structured `ErrorResponse`. |
| 7 | **`allow_origins=["*"]` CORS wildcard** | `allow_origins` reads from `CORS_ORIGINS` env var (comma-separated explicit URLs). `allow_methods` and `allow_headers` are also restricted to only what the API needs. |
| 8 | **Container running as `root` user** | Runtime stage creates `aiuser` (UID 1001), files are `--chown=aiuser:aiuser`, and `USER aiuser` is set before `CMD`. Process never runs as root. |
