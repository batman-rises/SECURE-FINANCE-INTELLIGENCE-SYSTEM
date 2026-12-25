from src.federated.data_loader import (
    create_shared_scaler,
    load_institution_data
)

# Create the common feature scaler
scaler = create_shared_scaler()

# Load Bank A's local training data
X, y = load_institution_data("bank_a", scaler)

# Display the shape and data types
print("Feature shape:", X.shape)
print("Label shape:", y.shape)
print("Feature type:", X.dtype)
print("Label type:", y.dtype)