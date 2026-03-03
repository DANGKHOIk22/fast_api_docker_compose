"""
Train a simple Linear Regression model on the California Housing dataset
and save it to app/model.pkl for serving via the FastAPI endpoint.

Features (8 total):
  MedInc, HouseAge, AveRooms, AveBedrms, Population, AveOccup, Latitude, Longitude

Target: Median house value (in $100k)
"""

import os
import joblib
from sklearn.datasets import fetch_california_housing
from sklearn.linear_model import LinearRegression
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_squared_error, r2_score


def main():
    # ── Load dataset ──────────────────────────────────────────────
    data = fetch_california_housing()
    X, y = data.data, data.target
    feature_names = data.feature_names

    print(f"Dataset loaded: {X.shape[0]} samples, {X.shape[1]} features")
    print(f"Features: {feature_names}")

    # ── Train / Test split ────────────────────────────────────────
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42
    )

    # ── Train model ───────────────────────────────────────────────
    model = LinearRegression()
    model.fit(X_train, y_train)

    # ── Evaluate ──────────────────────────────────────────────────
    y_pred = model.predict(X_test)
    mse = mean_squared_error(y_test, y_pred)
    r2 = r2_score(y_test, y_pred)
    print(f"MSE : {mse:.4f}")
    print(f"R²  : {r2:.4f}")

    # ── Save model ────────────────────────────────────────────────
    model_path = os.path.join("app", "model.pkl")
    os.makedirs("app", exist_ok=True)
    joblib.dump(model, model_path)
    print(f"Model saved to {model_path}")


if __name__ == "__main__":
    main()
