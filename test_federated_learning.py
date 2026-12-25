
from src.federated.coordinator import run_federated_round
from src.federated.evaluation import evaluate_global_model


# STEP 1: Run one complete Federated Learning round
# Bank A, Bank B and Bank C train locally.
# Their model parameters are combined using FedAvg.
global_model = run_federated_round(epochs=1)


# STEP 2: Evaluate the aggregated global model
# Use the independent test dataset that was never used for training.
print("\nEvaluating the Global Fraud Detection Model...")

evaluate_global_model(global_model)


# STEP 3: Confirm successful execution
print("\nFederated Learning and evaluation completed!")
