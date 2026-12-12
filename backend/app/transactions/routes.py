
from io import BytesIO

import pandas as pd
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, status
from pydantic import ValidationError

from app.database import db
from app.auth.dependencies import get_current_user
from app.transactions.schemas import TransactionSchema


router = APIRouter(
    prefix="/transactions",
    tags=["Transactions"]
)

MAX_FILE_SIZE = 10 * 1024 * 1024
MAX_ROWS = 10000


# Upload, validate and store an institution's transaction dataset.
@router.post("/upload", status_code=status.HTTP_201_CREATED)
def upload_transactions(
    file: UploadFile = File(...),
    current_user: dict = Depends(get_current_user)
):

    # Ensure that the uploaded file is a CSV.
    if not file.filename or not file.filename.lower().endswith(".csv"):
        raise HTTPException(
            status_code=400,
            detail="Only CSV files are allowed"
        )

    # Read the file and enforce the maximum upload size.
    contents = file.file.read(MAX_FILE_SIZE + 1)

    if len(contents) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=413,
            detail="File size exceeds the 10 MB limit"
        )

    # Read the CSV into a Pandas DataFrame.
    try:
        df = pd.read_csv(BytesIO(contents))
    except Exception:
        raise HTTPException(
            status_code=400,
            detail="Unable to read the CSV file"
        )

    if df.empty:
        raise HTTPException(
            status_code=400,
            detail="CSV file contains no transaction records"
        )

    if len(df) > MAX_ROWS:
        raise HTTPException(
            status_code=400,
            detail="CSV cannot contain more than 10000 records"
        )

    # Check whether all required transaction columns are present.
    required_columns = set(TransactionSchema.model_fields.keys())
    missing_columns = required_columns - set(df.columns)

    if missing_columns:
        raise HTTPException(
            status_code=422,
            detail={
                "message": "Missing required columns",
                "missing_columns": sorted(missing_columns)
            }
        )

    # Prevent duplicate transaction IDs within the uploaded dataset.
    if df["transaction_id"].duplicated().any():
        raise HTTPException(
            status_code=422,
            detail="Duplicate transaction IDs found in CSV"
        )

    # Validate every row before inserting anything into MongoDB.
    records = []
    errors = []

    df = df.astype(object).where(pd.notna(df), None)

    for index, row in enumerate(df.to_dict(orient="records"), start=2):
        try:
            transaction = TransactionSchema.model_validate(row)

            record = transaction.model_dump()
            record["institution_id"] = current_user["institution_id"]

            records.append(record)

        except ValidationError as error:
            errors.append({
                "row": index,
                "errors": error.errors()
            })

            if len(errors) >= 10:
                break

    # Reject the entire upload if any transaction fails validation.
    if errors:
        raise HTTPException(
            status_code=422,
            detail={
                "message": "Transaction validation failed",
                "errors": errors
            }
        )

    # Store the validated transactions in MongoDB.
    result = db.transactions.insert_many(records)

    return {
        "message": "Transactions uploaded successfully",
        "institution_id": current_user["institution_id"],
        "total_uploaded": len(result.inserted_ids)
    }

"""
UploadFile	Receives uploaded files in FastAPI
pd.read_csv()	Converts CSV data into a DataFrame
model_validate()	Validates each transaction against our Pydantic schema
insert_many()	Inserts multiple records into MongoDB
institution_id	Associates uploaded records with the authenticated institution
"""