
from __future__ import annotations
import os, joblib, pandas as pd
from sklearn.pipeline import Pipeline
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, f1_score
from typing import Dict, Any

MODEL_PATH = os.getenv("MODEL_PATH", "/app/app/model.pkl")

FEATURES = ["estimated_hours", "complexity", "urgency"]

def _build_pipeline() -> Pipeline:
    pre = ColumnTransformer([("num", StandardScaler(), FEATURES)])
    clf = LogisticRegression(max_iter=200)
    return Pipeline(steps=[("pre", pre), ("clf", clf)])

def train_model(df: pd.DataFrame) -> Dict[str, Any]:
    X = df[FEATURES]
    y = (df["priority"] >= 3).astype(int)  # binary classification: high priority or not
    pipe = _build_pipeline().fit(X, y)
    preds = pipe.predict(X)
    metrics = {"accuracy": float(accuracy_score(y, preds)), "f1": float(f1_score(y, preds))}
    joblib.dump(pipe, MODEL_PATH)
    return {"path": MODEL_PATH, "metrics": metrics}

def load_model() -> Pipeline | None:
    if os.path.exists(MODEL_PATH):
        return joblib.load(MODEL_PATH)
    return None

def predict(payload: dict) -> Dict[str, Any]:
    model = load_model()
    if model is None:
        raise RuntimeError("Model not trained yet. Call /train first or seed sample data.")
    X = pd.DataFrame([payload])[FEATURES]
    proba = float(model.predict_proba(X)[0][1])
    pred = int(model.predict(X)[0])
    # Map back to a 1-5 priority for nice UI (simple heuristic)
    priority = 5 if proba > 0.85 else 4 if proba > 0.7 else 3 if proba > 0.5 else 2 if proba > 0.3 else 1
    return {"pred_class": pred, "priority": priority, "proba": proba}
