
import torch

from src.federated.secure_aggregation import secure_aggregate


# Simulate weighted model contributions from three banks
weighted_updates = {
    "bank_a": {
        "weight": torch.tensor([10.0, 20.0]),
        "bias": torch.tensor([2.0])
    },
    "bank_b": {
        "weight": torch.tensor([30.0, 40.0]),
        "bias": torch.tensor([4.0])
    },
    "bank_c": {
        "weight": torch.tensor([50.0, 60.0]),
        "bias": torch.tensor([6.0])
    }
}


# Calculate the expected sum without masking
expected = {}

for parameter_name in weighted_updates["bank_a"]:
    expected[parameter_name] = sum(
        update[parameter_name]
        for update in weighted_updates.values()
    )


# Perform secure aggregation
aggregated = secure_aggregate(weighted_updates)


# Verify that the masks cancel correctly
for parameter_name in expected:
    assert torch.allclose(
        aggregated[parameter_name],
        expected[parameter_name],
        atol=1e-5
    )


print("Secure aggregation test passed!")
print("Expected:", expected)
print("Aggregated:", aggregated)
