"""
What will it do?
1. Initialise the global model.
2. Create the shared scaler.
3. Send the global model to all three institutions.
4. Collect their locally trained models.
5. Apply FedAvg using their dataset sizes.
6. Update the global model.
This completes one Federated Learning round.
"""

import pandas as pd
from pathlib import Path

from src.federated.model import FraudDetectionModel
from src.federated.data_loader import create_shared_scaler
from src.federated.local_training import train_local_model
from src.federated.secure_aggregation import secure_aggregate


DATA_DIR = Path("data/processed/federated")


def run_federated_round(epochs=1):

    # Initialise the global fraud detection model
    global_model = FraudDetectionModel(input_size=30)

    # Create the scaler using training data
    scaler = create_shared_scaler()

    # Participating financial institutions
    institutions = ["bank_a", "bank_b", "bank_c"]

    local_models = []
    data_sizes = []

    # Train a local model at each institution
    for institution in institutions:

        print(f"\nTraining {institution}...")

        local_model = train_local_model(
            institution_name=institution,
            scaler=scaler,
            global_model=global_model,
            epochs=epochs
        )

        local_models.append(local_model)

        # Dynamically calculate the institution's dataset size
        data = pd.read_csv(DATA_DIR / f"{institution}.csv")
        data_sizes.append(len(data))

    # Calculate the total number of training records
    total_data = sum(data_sizes)

    # Prepare weighted local model contributions
    weighted_updates = {}

    for institution, local_model, data_size in zip(
        institutions, local_models, data_sizes
    ):

        # Calculate the institution's contribution weight
        weight = data_size / total_data

        # Multiply each model parameter by its contribution weight
        weighted_updates[institution] = {
            name: parameter * weight
            for name, parameter in local_model.state_dict().items()
        }

    # Aggregate weighted contributions using pairwise additive masking
    global_parameters = secure_aggregate(weighted_updates)

    # Update the global model with aggregated parameters
    global_model.load_state_dict(global_parameters)

    print("\nFederated Learning with secure aggregation completed!")

    return global_model
