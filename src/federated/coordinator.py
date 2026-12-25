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
from src.federated.model import FraudDetectionModel
from src.federated.data_loader import create_shared_scaler
from src.federated.local_training import train_local_model
from src.federated.aggregator import federated_averaging


def run_federated_round(epochs=1):
    """
    Coordinate one round of Federated Learning
    between three simulated financial institutions.
    """

    # STEP 1: Initialise the global fraud detection model
    global_model = FraudDetectionModel(input_size=30)

    # STEP 2: Create the shared feature scaler
    scaler = create_shared_scaler()

    # STEP 3: Define the participating institutions
    institutions = ["bank_a", "bank_b", "bank_c"]

    # Store locally trained models and their dataset sizes
    local_models = []
    data_sizes = []

    # STEP 4: Send the global model to each institution
    for institution in institutions:

        print(f"\nTraining {institution}...")

        # Each institution trains a local copy of the global model
        local_model = train_local_model(
            institution_name=institution,
            scaler=scaler,
            global_model=global_model,
            epochs=epochs
        )

        # Collect the updated local model
        local_models.append(local_model)

        # Record the number of local training records
        data_sizes.append(94935 if institution == "bank_a" else 94936)

    # STEP 5: Aggregate local model parameters using FedAvg
    global_parameters = federated_averaging(
        local_models,
        data_sizes
    )

    # STEP 6: Update the global model with aggregated parameters
    global_model.load_state_dict(global_parameters)

    print("\nFederated Learning round completed!")

    # Return the updated global model
    return global_model
