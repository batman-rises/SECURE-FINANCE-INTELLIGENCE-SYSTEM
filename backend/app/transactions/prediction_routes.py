from datetime import datetime, timezone

from bson import ObjectId
from fastapi import APIRouter, Body, Depends, HTTPException

from app.auth.dependencies import require_roles
from app.database import db

from fastapi import Query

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
        institution_id = current_user.get("institution_id")

        if not institution_id:
            raise HTTPException(
                status_code=403,
                detail="User is not assigned to an institution."
            )

        model, scaler, threshold = load_model_artifacts()

        result = predict_transaction(
            transaction,
            model,
            scaler,
            threshold
        )

        prediction_record = {
            "institution_id": institution_id,
            "user_id": current_user["user_id"],
            "fraud_probability": result["fraud_probability"],
            "prediction": result["prediction"],
            "status": result["status"],
            "created_at": datetime.now(timezone.utc)
        }

        db.predictions.insert_one(prediction_record)

        return {
            **result,
            "message": "Prediction saved successfully."
        }

    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


# API endpoint to retrieve prediction history for the user's institution.
@router.get("/history")
def prediction_history(
    # Maximum number of records to return (default 20, maximum 100).
    limit: int = Query(default=20, ge=1, le=100),

    # Number of records to skip (used for pagination).
    skip: int = Query(default=0, ge=0),

    # Only analysts and consortium administrators can access this endpoint.
    current_user: dict = Depends(
        require_roles("analyst", "consortium_admin")
    )
):
    # Get the institution ID of the authenticated user.
    institution_id = current_user.get("institution_id")

    # Prevent users without institution membership from accessing history.
    if not institution_id:
        raise HTTPException(
            status_code=403,
            detail="User is not assigned to an institution."
        )

    # Restrict the database query to this institution's predictions.
    query = {"institution_id": institution_id}

    # Count all prediction records belonging to this institution.
    total = db.predictions.count_documents(query)

    # Retrieve the latest predictions first, applying pagination.
    records = list(
        db.predictions.find(query, {"_id": 0})
        .sort("created_at", -1)  # Newest predictions first.
        .skip(skip)              # Skip previously retrieved records.
        .limit(limit)            # Return only the requested number.
    )

    # Return the total count, retrieved count and prediction records.
    return {
        "total_records": total,
        "returned_records": len(records),
        "predictions": records
    }

"""
This endpoint:
- Retrieves predictions belonging to the user's institution.
- Shows newest predictions first.
- Limits results to 100 records.
- Does not expose MongoDB document IDs.
"""

#Purpose: This endpoint gives us the institution's overall fraud prediction statistics without retrieving every prediction record.
# Returns fraud prediction statistics for the authenticated user's institution.
@router.get("/summary")
def prediction_summary(
    # Only analysts and consortium administrators can access this endpoint.
    current_user: dict = Depends(
        require_roles("analyst", "consortium_admin")
    )
):
    # Retrieve the institution ID from the authenticated user's details.
    institution_id = current_user.get("institution_id")

    # Ensure the user belongs to an institution.
    if not institution_id:
        raise HTTPException(
            status_code=403,
            detail="User is not assigned to an institution."
        )

    # Filter all database operations to the user's institution.
    query = {"institution_id": institution_id}

    # Count all predictions made by this institution.
    total = db.predictions.count_documents(query)

    # Count transactions classified as fraudulent (prediction = 1).
    fraud = db.predictions.count_documents({
        **query,
        "prediction": 1
    })

    # Count transactions classified as legitimate (prediction = 0).
    legitimate = db.predictions.count_documents({
        **query,
        "prediction": 0
    })

    # Return the statistics for display on the SFIS dashboard.
    return {
        "total_predictions": total,
        "fraud_predictions": fraud,
        "legitimate_predictions": legitimate
    }