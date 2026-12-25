
import torch

from src.federated.model import FraudDetectionModel
from src.federated.data_loader import create_shared_scaler
from src.federated.local_training import train_local_model


# STEP 1: Create the shared scaler
scaler = create_shared_scaler()


# STEP 2: Initialise the global model
# This model will act as the starting point for all institutions.
global_model = FraudDetectionModel(input_size=30)


# STEP 3: Save the original global model parameters
# We'll use these later to check whether the global model changed.
original_parameters = {
    name: parameter.clone()
    for name, parameter in global_model.state_dict().items()
}


# STEP 4: Train Bank A using a copy of the global model
bank_a_model = train_local_model(
    institution_name="bank_a",
    scaler=scaler,
    global_model=global_model,
    epochs=1
)


# STEP 5: Check whether local training changed the local model
local_parameters = bank_a_model.state_dict()

local_changed = any(
    not torch.equal(original_parameters[name], local_parameters[name])
    for name in original_parameters
)

print("\nLocal model parameters updated:", local_changed)


# STEP 6: Check whether the original global model remained unchanged
global_unchanged = all(
    torch.equal(original_parameters[name], parameter)
    for name, parameter in global_model.state_dict().items()
)

print("Original global model unchanged:", global_unchanged)


# STEP 7: Confirm successful execution
print("\nGlobal-to-local training test completed!")
