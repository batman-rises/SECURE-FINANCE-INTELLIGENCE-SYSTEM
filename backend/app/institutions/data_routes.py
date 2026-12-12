
from fastapi import APIRouter, Depends, HTTPException, Query
from app.database import db
from app.auth.dependencies import get_current_user

# Create a separate router for institution-specific data APIs.
router = APIRouter(
    prefix="/institution-data",
    tags=["Institution Data"]
)


# Fetch records belonging exclusively to the authenticated user's institution.
@router.get("/my-records")
def get_my_institution_records(
    current_user: dict = Depends(get_current_user)
):

    # Retrieve the institution ID from the authenticated user's database record.
    institution_id = current_user.get("institution_id")

    # Prevent users without an institution association from accessing institution data.
    if not institution_id:
        return {
            "message": "No institution is associated with this account",
            "records": []
        }

    # Filter MongoDB records using the user's institution ID.
    # The MongoDB document ID is excluded from the returned records.
    records = list(db.institution_records.find(
        {"institution_id": institution_id},
        {"_id": 0}
    ))

    # Return the institution ID, record count and matching records.
    return {
        "institution_id": institution_id,
        "total_records": len(records),
        "records": records
    }


"""
What does this accomplish?
Suppose Bank A logs in. The endpoint extracts Bank A's institution ID from the authenticated user and queries MongoDB using that ID.

It never accepts an institution ID from the request itself. 
This is important because a user must not be able to change a request parameter to access another bank's records.
"""


# Retrieve transactions belonging only to the logged-in user's institution.
@router.get("/my-data")
def get_my_transactions(
    limit: int = Query(default=100, ge=1, le=1000),
    current_user: dict = Depends(get_current_user)
):

    # Obtain the institution ID from the authenticated user.
    institution_id = current_user.get("institution_id")

    if not institution_id:
        raise HTTPException(
            status_code=403,
            detail="No institution is associated with this account"
        )

    # Fetch only this institution's transactions, newest first.
    transactions = list(
        db.transactions.find(
            {"institution_id": institution_id},
            {"_id": 0}
        )
        .sort("timestamp", -1)
        .limit(limit)
    )

    # Count all transactions belonging to this institution.
    total_records = db.transactions.count_documents({
        "institution_id": institution_id
    })

    return {
        "institution_id": institution_id,
        "total_records": total_records,
        "returned_records": len(transactions),
        "transactions": transactions
    }

"""
find() retrieves matching MongoDB documents.
sort("timestamp", -1) displays newest transactions first.
limit() controls how many records are returned.
count_documents() counts all records for that institution.
The institution ID comes from the authenticated user, never from the request.
"""