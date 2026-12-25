
import torch


def secure_aggregate(weighted_updates):
    """
    Simulates secure aggregation using pairwise additive masks.

    Each institution adds or subtracts shared random masks.
    These masks cancel when all masked updates are summed.
    """

    # Get the names of participating institutions
    institutions = list(weighted_updates.keys())

    # Create a copy of each institution's weighted model update
    masked_updates = {}

    for institution in institutions:
        masked_updates[institution] = {
            parameter_name: tensor.clone()
            for parameter_name, tensor in weighted_updates[institution].items()
        }

    # Generate pairwise masks between every pair of institutions
    for i in range(len(institutions)):
        for j in range(i + 1, len(institutions)):

            bank_a = institutions[i]
            bank_b = institutions[j]

            # Process every model parameter separately
            for parameter_name in weighted_updates[bank_a]:

                # Generate a random mask with the same shape as the parameter
                mask = torch.randn_like(
                    weighted_updates[bank_a][parameter_name]
                )

                # Bank A adds the mask
                masked_updates[bank_a][parameter_name] += mask

                # Bank B subtracts the same mask
                masked_updates[bank_b][parameter_name] -= mask

    # Aggregate all masked institutional contributions
    aggregated_update = {}

    for parameter_name in weighted_updates[institutions[0]]:

        aggregated_update[parameter_name] = torch.zeros_like(
            weighted_updates[institutions[0]][parameter_name]
        )

        for institution in institutions:
            aggregated_update[parameter_name] += (
                masked_updates[institution][parameter_name]
            )

    return aggregated_update
