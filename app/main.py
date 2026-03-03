"""
FastAPI application entry point.
"""

import os
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.database import init_db
from app.models.schemas import ErrorResponse, ValidationErrorDetail
from app.routers.api import router as api_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup: initialise DB table. Shutdown: nothing special."""
    init_db()
    yield


app = FastAPI(
    title="House Price Prediction API",
    description=(
        "Predict California median house prices using a Linear Regression model. "
        "Send comma-separated features to POST /predict and results are saved "
        "to PostgreSQL."
    ),
    version="1.0.0",
    lifespan=lifespan,
)


# ── Custom 422 handler — structured, readable error body ──────────
@app.exception_handler(RequestValidationError)
async def validation_exception_handler(
    request: Request, exc: RequestValidationError
) -> JSONResponse:
    errors = [
        ValidationErrorDetail(
            field=" → ".join(str(loc) for loc in err["loc"]),
            message=err["msg"],
        )
        for err in exc.errors()
    ]
    body = ErrorResponse(status=422, errors=errors)
    return JSONResponse(status_code=422, content=body.model_dump())


# ── CORS — explicit origin allowlist (no wildcard) ────────────────
# Set CORS_ORIGINS env var as comma-separated URLs, e.g.:
#   CORS_ORIGINS=https://myapp.com,https://admin.myapp.com
ALLOWED_ORIGINS = [
    origin.strip()
    for origin in os.getenv(
        "CORS_ORIGINS",
        "http://localhost:3000,http://localhost:8000",
    ).split(",")
    if origin.strip()
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type", "Authorization"],
)

app.include_router(api_router)
