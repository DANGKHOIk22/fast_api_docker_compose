"""
Pydantic models for request / response validation.
"""

from datetime import datetime
from pydantic import BaseModel, Field, field_validator


NUM_FEATURES = 8
FEATURE_NAMES = (
    "MedInc", "HouseAge", "AveRooms", "AveBedrms",
    "Population", "AveOccup", "Latitude", "Longitude",
)


# ── Request ───────────────────────────────────────────────────────
class PredictionRequest(BaseModel):
    """
    Comma-separated string of exactly 8 numeric house features:
    MedInc, HouseAge, AveRooms, AveBedrms, Population, AveOccup, Latitude, Longitude
    """
    text: str = Field(
        ...,
        min_length=1,
        max_length=200,
        example="8.3252,41.0,6.984,1.024,322.0,2.556,37.88,-122.23",
        description=(
            f"Comma-separated house features ({NUM_FEATURES} values): "
            + ", ".join(FEATURE_NAMES)
        ),
    )

    @field_validator("text")
    @classmethod
    def validate_features(cls, v: str) -> str:
        parts = [p.strip() for p in v.split(",")]
        if len(parts) != NUM_FEATURES:
            raise ValueError(
                f"Expected {NUM_FEATURES} comma-separated values "
                f"({', '.join(FEATURE_NAMES)}), got {len(parts)}."
            )
        for i, part in enumerate(parts):
            try:
                float(part)
            except ValueError:
                raise ValueError(
                    f"Feature '{FEATURE_NAMES[i]}' (position {i + 1}) "
                    f"must be numeric, got '{part}'."
                )
        return v


# ── Response ──────────────────────────────────────────────────────
class PredictionResponse(BaseModel):
    id: int
    input_text: str
    predicted_price: float
    created_at: datetime


# ── Error (used by 422 handler) ───────────────────────────────────
class ValidationErrorDetail(BaseModel):
    field: str
    message: str


class ErrorResponse(BaseModel):
    status: int = 422
    errors: list[ValidationErrorDetail]


class HealthResponse(BaseModel):
    status: str = "ok"
    version: str = "1.0.0"

