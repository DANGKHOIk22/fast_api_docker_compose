"""
Business logic: feature parsing, ML prediction, and database persistence.
"""

import os
from datetime import datetime

import joblib
import numpy as np

from app.database import get_connection
from utils.logger import logger

# ── Model singleton ───────────────────────────────────────────────
_model = None
MODEL_PATH = os.path.join(os.path.dirname(__file__), "model.pkl")

FEATURE_NAMES = [
    "MedInc", "HouseAge", "AveRooms", "AveBedrms",
    "Population", "AveOccup", "Latitude", "Longitude",
]
NUM_FEATURES = len(FEATURE_NAMES)


def _load_model():
    """Lazy-load the trained model from disk."""
    global _model
    if _model is None:
        logger.info(f"Loading model from {MODEL_PATH}")
        _model = joblib.load(MODEL_PATH)
    return _model


# ── Feature parsing ───────────────────────────────────────────────
def parse_features(text: str) -> list[float]:
    """
    Parse a comma-separated string into a list of floats.

    Raises ValueError if the number of features is wrong or values are
    not numeric.
    """
    parts = [p.strip() for p in text.split(",")]
    if len(parts) != NUM_FEATURES:
        raise ValueError(
            f"Expected {NUM_FEATURES} features ({', '.join(FEATURE_NAMES)}), "
            f"got {len(parts)}."
        )
    try:
        return [float(v) for v in parts]
    except ValueError:
        raise ValueError("All feature values must be numeric.")


# ── Prediction ────────────────────────────────────────────────────
def predict(features: list[float]) -> float:
    """Run the model and return the predicted price (unit: $100k)."""
    model = _load_model()
    X = np.array(features).reshape(1, -1)
    prediction = model.predict(X)[0]
    return round(float(prediction), 4)


# ── Database persistence ──────────────────────────────────────────
def save_prediction(input_text: str, predicted_price: float) -> dict:
    """Insert a prediction into the DB and return the full row."""
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                INSERT INTO predictions (input_text, predicted_price)
                VALUES (%s, %s)
                RETURNING id, input_text, predicted_price, created_at;
                """,
                (input_text, predicted_price),
            )
            row = cur.fetchone()
        conn.commit()
        logger.info(f"Prediction saved: id={row['id']}, price={predicted_price}")
        return dict(row)
    except Exception as e:
        conn.rollback()
        logger.error(f"Failed to save prediction: {e}")
        raise
    finally:
        conn.close()


def get_all_predictions() -> list[dict]:
    """Return every prediction stored in the database."""
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT id, input_text, predicted_price, created_at "
                "FROM predictions ORDER BY created_at DESC;"
            )
            rows = cur.fetchall()
        return [dict(r) for r in rows]
    finally:
        conn.close()
