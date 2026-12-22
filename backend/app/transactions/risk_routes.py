from fastapi import APIRouter, Depends, HTTPException

from app.auth.dependencies import require_roles
from app.database import db

router = APIRouter(
    prefix="/risk",
    tags=["Institutional Risk Analysis"]
)


# Generate transaction-based risk statistics for an institution.
@router.get("/institution")
def institution_risk(
    current_user: dict = Depends(
        require_roles("analyst", "consortium_admin")
    )
):
    # Identify the authenticated user's institution.
    institution_id = current_user.get("institution_id")

    if not institution_id:
        raise HTTPException(
            status_code=403,
            detail="User is not assigned to an institution."
        )

    # Retrieve only transactions belonging to this institution.
    query = {"institution_id": institution_id}

    total_transactions = db.transactions.count_documents(query)

    # Calculate transaction volume and fraud-related statistics.
    result = list(db.transactions.aggregate([
        {"$match": query},
        {
            "$group": {
                "_id": None,
                "total_amount": {"$sum": "$amount"},
                "fraud_count": {
                    "$sum": {"$cond": [{"$eq": ["$is_fraud", 1]}, 1, 0]}
                },
                "fraud_amount": {
                    "$sum": {
                        "$cond": [
                            {"$eq": ["$is_fraud", 1]},
                            "$amount",
                            0
                        ]
                    }
                }
            }
        }
    ]))

    if not result:
        return {
            "total_transactions": 0,
            "fraud_transactions": 0,
            "legitimate_transactions": 0,
            "fraud_rate": 0,
            "total_transaction_amount": 0,
            "fraud_amount": 0,
            "risk_level": "No Data"
        }

    data = result[0]

    fraud_count = data["fraud_count"]
    legitimate_count = total_transactions - fraud_count

    fraud_rate = (
        fraud_count / total_transactions * 100
        if total_transactions else 0
    )

    # Apply a simple prototype risk classification.
    if fraud_rate >= 5:
        risk_level = "High"
    elif fraud_rate >= 2:
        risk_level = "Medium"
    else:
        risk_level = "Low"

    return {
        "total_transactions": total_transactions,
        "fraud_transactions": fraud_count,
        "legitimate_transactions": legitimate_count,
        "fraud_rate": round(fraud_rate, 2),
        "total_transaction_amount": round(data["total_amount"], 2),
        "fraud_amount": round(data["fraud_amount"], 2),
        "risk_level": risk_level
    }


"""
Institutional Risk Analysis

This endpoint analyses transaction records belonging to an institution.

It calculates:
1. Total transaction count.
2. Total transaction amount.
3. Fraud and legitimate transaction counts.
4. Fraud rate as a percentage.
5. Total amount associated with fraud-labelled transactions.
6. A basic risk category based on predefined thresholds.

The results help institutions understand their transaction-level
fraud indicators.
"""


# Analyse fraud distribution across different transaction types.
@router.get("/transaction-types")
def transaction_type_risk(
    current_user: dict = Depends(
        require_roles("analyst", "consortium_admin")
    )
):
    # Identify the authenticated user's institution.
    institution_id = current_user.get("institution_id")

    if not institution_id:
        raise HTTPException(
            status_code=403,
            detail="User is not assigned to an institution."
        )

    # Retrieve transaction statistics grouped by transaction type.
    results = list(db.transactions.aggregate([
        {"$match": {"institution_id": institution_id}},
        {
            "$group": {
                "_id": "$transaction_type",
                "total_transactions": {"$sum": 1},
                "fraud_transactions": {
                    "$sum": {
                        "$cond": [
                            {"$eq": ["$is_fraud", 1]},
                            1,
                            0
                        ]
                    }
                },
                "total_amount": {"$sum": "$amount"}
            }
        },
        {"$sort": {"total_transactions": -1}}
    ]))

    # Format the aggregation results for the API response.
    transaction_types = []

    for item in results:
        transaction_types.append({
            "transaction_type": item["_id"],
            "total_transactions": item["total_transactions"],
            "fraud_transactions": item["fraud_transactions"],
            "fraud_rate": round(
                item["fraud_transactions"] /
                item["total_transactions"] * 100, 2
            ),
            "total_amount": round(item["total_amount"], 2)
        })

    return {
        "transaction_type_analysis": transaction_types
    }

"""
Transaction Type Risk Analysis

This endpoint analyses transactions by their type:
payment, transfer, withdrawal and deposit.

For each transaction type, it calculates:
1. Total number of transactions.
2. Number of fraud-labelled transactions.
3. Fraud rate as a percentage.
4. Total transaction amount.

MongoDB aggregation is used to group records and calculate
these statistics efficiently.

The results help identify transaction categories that may
require further fraud investigation.
"""