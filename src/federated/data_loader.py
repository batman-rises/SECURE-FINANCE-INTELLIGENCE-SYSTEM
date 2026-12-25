
import pandas as pd
import torch

from pathlib import Path
from sklearn.preprocessing import StandardScaler


# Directory containing the three simulated institutions' datasets
DATA_DIR = Path("data/processed/federated")


def load_institution_data(institution_name, scaler):
    """
    Load one institution's dataset and convert it into
    PyTorch tensors that can be used for local training.
    """

    # Build the path to the institution's CSV file
    file_path = DATA_DIR / f"{institution_name}.csv"

    # Read the institution's transaction data
    data = pd.read_csv(file_path)

    # Separate input features from the target fraud label
    X = data.drop("Class", axis=1)
    y = data["Class"]

    # Standardise Time and Amount using the shared scaler.
    # V1-V28 are already PCA-transformed features.
    X[["Time", "Amount"]] = scaler.transform(X[["Time", "Amount"]])

    # Convert features into float32 tensors for PyTorch
    X_tensor = torch.tensor(X.values, dtype=torch.float32)

    # Convert fraud labels into float32 tensors
    y_tensor = torch.tensor(y.values, dtype=torch.float32).reshape(-1, 1)

    # Return the prepared features and labels
    return X_tensor, y_tensor


def create_shared_scaler():
    """
    Create a common scaler using training data only.

    The independent test dataset must never be used
    to calculate scaling statistics.
    """

    # Store the Time and Amount columns from training institutions
    institution_data = []

    for bank in ["bank_a", "bank_b", "bank_c"]:

        # Load only the institution's training dataset
        data = pd.read_csv(DATA_DIR / f"{bank}.csv")

        # Collect the columns that require standardisation
        institution_data.append(data[["Time", "Amount"]])

    # Combine training feature values for shared preprocessing
    combined_data = pd.concat(
        institution_data,
        ignore_index=True
    )

    # Calculate mean and standard deviation from training data only
    scaler = StandardScaler()
    scaler.fit(combined_data)

    return scaler
