from __future__ import annotations

from fastapi import APIRouter

from app.schemas import PredictionRequest, PredictionResponse
from app.services.prediction import predictor

router = APIRouter(tags=["prediction"])


@router.post("/predict/sla", response_model=PredictionResponse)
def predict_sla(payload: PredictionRequest) -> PredictionResponse:
    return predictor.predict(payload)
