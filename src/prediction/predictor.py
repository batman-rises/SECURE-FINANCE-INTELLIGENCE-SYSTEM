from pathlib import Path
import joblib
import numpy as np


def load_model_artifacts():
    project_root = Path(__file__).resolve().parents[2]
    model_dir = project_root / "models"

    saved_model = joblib.load(
        model_dir / "sfis_fraud_model.pkl"
    )

    scaler = joblib.load(
        model_dir / "standard_scaler.pkl"
    )

    return (
        saved_model["model"],
        scaler,
        saved_model["threshold"]
    )


"""
Understand what we just wrote
- Path: Helps us work with file and folder paths.
- __file__: Refers to the current Python file.
- parents[2]: Takes us back to the SFIS project root.
- joblib.load(): Loads previously saved Python objects.
- return: Gives us three things:
  1. Trained Random Forest model.
  2. StandardScaler.
  3. Classification threshold (0.3).
"""


import pandas as pd

def predict_transaction(transaction, model, scaler, threshold):
    required_features = list(model.feature_names_in_)

    if set(transaction.keys()) != set(required_features): 
        raise ValueError("Invalid transaction features.")

    #"This checks that the transaction contains exactly the features expected by the trained model."
    
    df = pd.DataFrame([transaction])

    # Arrange features in the exact training order
    df = df[required_features]

    df = df.apply(pd.to_numeric, errors="coerce")

    if not np.isfinite(df.to_numpy()).all():
        raise ValueError("Transaction contains invalid numerical values.")

    """
        What does this do?
    - pd.to_numeric() converts values into numbers.
    - errors="coerce" converts invalid values into NaN.
    - np.isfinite() checks for NaN, positive infinity and negative infinity.
    - If any invalid value exists, we raise a ValueError.
    """

    df[["Time", "Amount"]] = scaler.transform(
        df[["Time", "Amount"]]
    )

    probability = model.predict_proba(df)[0][1]

    prediction = int(probability >= threshold)

    return {
        "fraud_probability": round(float(probability), 4),
        "prediction": prediction,
        "status": "Fraud" if prediction == 1 else "Legitimate"
    }

"""
Understand the flow
1. Convert the transaction dictionary into a DataFrame.
2. Scale Time and Amount using our saved scaler.
3. Get the fraud probability using predict_proba().
4. Compare probability against our 0.3 threshold.
5. Return the result.
"""