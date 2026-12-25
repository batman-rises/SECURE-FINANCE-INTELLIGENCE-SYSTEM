
"""
LOCAL TRAINING MODULE

Purpose:
Each simulated financial institution trains its own
fraud detection model using its local transaction data.

Federated Learning workflow:
1. Load local data.
2. Prepare data in batches.
3. Create a neural network.
4. Handle class imbalance.
5. Perform forward propagation.
6. Calculate prediction error (loss).
7. Perform backpropagation.
8. Update model weights.
9. Return the locally trained model.

The trained model will later be used for FedAvg aggregation.
"""

import torch
import torch.nn as nn

from torch.utils.data import TensorDataset, DataLoader

from src.federated.model import FraudDetectionModel
from src.federated.data_loader import load_institution_data



def train_local_model(institution_name, scaler, global_model, epochs=1):
    """
    Train a copy of the global model using one institution's
    local dataset and return its updated model parameters.
    """

    # STEP 1: Load the institution's private training data
    X, y = load_institution_data(institution_name, scaler)

    # STEP 2: Prepare the data in batches
    dataset = TensorDataset(X, y)

    data_loader = DataLoader(
        dataset,
        batch_size=2048,
        shuffle=True
    )

    # STEP 3: Create a local copy of the global model
    # All institutions start with identical global parameters.
    model = FraudDetectionModel(input_size=X.shape[1])
    model.load_state_dict(global_model.state_dict())
    """
    model.load_state_dict(global_model.state_dict()) :    It copies the global model's learned parameters into the local model.
                                                            The original global model remains unchanged.
    """
    # STEP 4: Handle the imbalance between fraud and legitimate records
    positive_count = y.sum()
    negative_count = len(y) - positive_count

    pos_weight = negative_count / positive_count

    # STEP 5: Define the loss function and optimiser
    criterion = nn.BCEWithLogitsLoss(pos_weight=pos_weight)

    optimizer = torch.optim.Adam(
        model.parameters(),
        lr=0.001
    )

    # STEP 6: Train the local copy of the global model
    for epoch in range(epochs):

        total_loss = 0

        for batch_X, batch_y in data_loader:

            # Clear gradients from the previous batch
            optimizer.zero_grad()

            # Forward pass: generate prediction scores
            predictions = model(batch_X)

            # Calculate prediction error
            loss = criterion(predictions, batch_y)

            # Backpropagation: calculate gradients
            loss.backward()

            # Update local model weights
            optimizer.step()

            total_loss += loss.item()

        # Display average training loss
        average_loss = total_loss / len(data_loader)

        print(
            f"{institution_name} | "
            f"Epoch {epoch + 1}/{epochs} | "
            f"Loss: {average_loss:.4f}"
        )

    # STEP 7: Return the locally updated model
    return model
