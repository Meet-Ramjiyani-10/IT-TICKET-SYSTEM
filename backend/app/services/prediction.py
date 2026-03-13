from __future__ import annotations

import json
from pathlib import Path

try:
    import joblib
except Exception:  # pragma: no cover
    joblib = None

try:
    import pandas as pd
except Exception:  # pragma: no cover
    pd = None

from app.config import settings
from app.schemas import PredictionRequest, PredictionResponse


class SLAPredictor:
    def __init__(self) -> None:
        self.model = None
        self.threshold = 0.4
        self._load_assets()

    def _load_assets(self) -> None:
        model_path: Path = settings.model_path
        config_path: Path = settings.model_config_path

        if model_path.exists() and joblib is not None:
            try:
                self.model = joblib.load(model_path)
            except Exception:
                # If sklearn/numpy runtime is unavailable, keep heuristic mode.
                self.model = None

        if config_path.exists():
            with config_path.open("r", encoding="utf-8") as f:
                cfg = json.load(f)
                self.threshold = float(cfg.get("sla_breach_threshold", self.threshold))

    def _heuristic_probability(self, payload: PredictionRequest) -> float:
        priority_score = {"1": 0.95, "2": 0.75, "3": 0.45, "4": 0.2}.get(payload.priority, 0.5)
        impact_score = {"1": 0.9, "2": 0.7, "3": 0.45, "4": 0.2}.get(payload.impact, 0.5)
        urgency_score = {"1": 0.95, "2": 0.7, "3": 0.4, "4": 0.2}.get(payload.urgency, 0.5)
        return round(min(0.99, (priority_score * 0.5) + (impact_score * 0.25) + (urgency_score * 0.25)), 4)

    def predict(self, payload: PredictionRequest) -> PredictionResponse:
        probability = None

        if self.model is not None and pd is not None:
            try:
                df = pd.DataFrame(
                    [
                        {
                            "priority": payload.priority,
                            "impact": payload.impact,
                            "urgency": payload.urgency,
                            "category": payload.category,
                            "subcategory": payload.subcategory,
                            "opened_at": payload.opened_at.isoformat(),
                            "opened_hour": payload.opened_at.hour,
                            "opened_dayofweek": payload.opened_at.weekday(),
                        }
                    ]
                )

                probs = self.model.predict_proba(df)
                probability = float(probs[0][1])
            except Exception:
                probability = None

        if probability is None:
            probability = self._heuristic_probability(payload)

        return PredictionResponse(
            breach_probability=round(probability, 4),
            breach_flag=probability >= self.threshold,
        )


predictor = SLAPredictor()
