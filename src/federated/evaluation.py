
import pandas as pd
import torch

from pathlib import Path
from sklearn.metrics import (
    classification_report,
    confusion_matrix,
    average_precision_score,
    roc_auc_score
)

from src.federated.data_loader import create_shared_scaler


# Path to the independent test dataset
TEST_PATH = Path("data/processed/test/test_data.csv")


def evaluate_global_model(global_model):
    """
    Evaluate the trained global model using independent test data.

    The test dataset is used only for evaluation,
    never for model training.
    """

    # STEP 1: Load the independent test dataset
    test_data = pd.read_csv(TEST_PATH)

    # Separate transaction features from actual fraud labels
    X_test = test_data.drop("Class", axis=1)
    y_test = test_data["Class"]

    # STEP 2: Apply the training-data scaler to test features
    scaler = create_shared_scaler()

    X_test[["Time", "Amount"]] = scaler.transform(
        X_test[["Time", "Amount"]]
    )

    # STEP 3: Convert test features into a PyTorch tensor
    X_tensor = torch.tensor(
        X_test.values,
        dtype=torch.float32
    )

    # STEP 4: Put the model into evaluation mode
    global_model.eval()

    # Disable gradient calculations because we are only evaluating
    with torch.no_grad():

        # Generate raw prediction scores from the neural network
        logits = global_model(X_tensor)

        # Convert raw scores into probabilities between 0 and 1
        probabilities = torch.sigmoid(logits).numpy().flatten()

    # STEP 5: Convert probabilities into binary predictions
    # A probability of 0.5 or higher is classified as fraud.
    predictions = (probabilities >= 0.6).astype(int)

    # STEP 6: Display evaluation metrics
    print("\nClassification Report:")
    print(classification_report(y_test, predictions, zero_division=0))

    print("\nConfusion Matrix:")
    print(confusion_matrix(y_test, predictions))

    print("\nPR-AUC:", average_precision_score(y_test, probabilities))
    print("ROC-AUC:", roc_auc_score(y_test, probabilities))
