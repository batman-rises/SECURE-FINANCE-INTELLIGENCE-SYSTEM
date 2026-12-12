
from pydantic import BaseModel, Field
from datetime import datetime
from typing import Literal


# Define the expected structure of an individual transaction.
class TransactionSchema(BaseModel):
    transaction_id: str = Field(min_length=1)
    amount: float = Field(gt=0)
    transaction_type: Literal[
        "payment",
        "transfer",
        "withdrawal",
        "deposit"
    ]
    timestamp: datetime
    sender_account: str
    receiver_account: str
    location: str
    is_fraud: int = Field(ge=0, le=1)
