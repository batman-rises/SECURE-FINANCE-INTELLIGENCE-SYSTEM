from src.prediction.predictor import (
    load_model_artifacts,
    predict_transaction
)

import pandas as pd

model, scaler, threshold = load_model_artifacts()

df = pd.read_csv("data/raw/creditcard.csv")

#sample_transactions = df.drop(columns=["Class"]).head(5)
sample_transactions = df[df["Class"] == 1].head(1).drop(
    columns=["Class"]
)

for _, row in sample_transactions.iterrows():
    transaction = row.to_dict()

    print(transaction)

    result = predict_transaction(
        transaction,
        model,
        scaler,
        threshold
    )

    print(result)


"""
What are we doing?
- Selecting five transactions.
- Processing each transaction individually.
- Generating its fraud probability and prediction.
- Printing each result.
"""