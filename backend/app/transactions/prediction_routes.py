from fastapi import APIRouter, Body, Depends, HTTPException

from app.auth.dependencies import get_current_user, require_roles
from src.prediction.predictor import (
    load_model_artifacts,
    predict_transaction
)

router = APIRouter(
    prefix="/transactions",
    tags=["Transaction Prediction"]
)


@router.post("/predict")
def predict(
    transaction: dict = Body(...),
    current_user: dict = Depends(
        require_roles("analyst", "consortium_admin")
    )
):
    try:
        model, scaler, threshold = load_model_artifacts()

        result = predict_transaction(
            transaction,
            model,
            scaler,
            threshold
        )

        return result

    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))