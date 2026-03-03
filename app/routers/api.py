"""
API router — houses the three main endpoints.
"""

from fastapi import APIRouter, HTTPException

from app.models.schemas import (
    HealthResponse,
    PredictionRequest,
    PredictionResponse,
)
from app.services.core import (
    get_all_predictions,
    parse_features,
    predict,
    save_prediction,
)

router = APIRouter()


# ── POST /predict ─────────────────────────────────────────────────
@router.post("/predict", response_model=PredictionResponse)
def create_prediction(req: PredictionRequest):
    """
    Accept a text string of comma-separated house features,
    predict the median house price, and persist the result.
    """
    try:
        features = parse_features(req.text)
    except ValueError as e:
        raise HTTPException(status_code=422, detail=str(e))

    predicted_price = predict(features)
    row = save_prediction(req.text, predicted_price)
    return PredictionResponse(**row)


# ── GET /predictions ──────────────────────────────────────────────
@router.get("/predictions", response_model=list[PredictionResponse])
def list_predictions():
    """Return all saved predictions."""
    rows = get_all_predictions()
    return [PredictionResponse(**r) for r in rows]


# ── GET /health ───────────────────────────────────────────────────
@router.get("/health", response_model=HealthResponse)
def health_check():
    """Simple liveness / readiness probe."""
    return HealthResponse()
