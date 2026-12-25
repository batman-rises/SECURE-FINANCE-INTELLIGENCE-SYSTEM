"""
What will this file do?

It will receive the locally trained models from Bank A, Bank B and Bank C, then calculate the weighted average of their parameters.
"""


import torch


def federated_averaging(local_models, data_sizes):
    """
    Combine locally trained models using Federated Averaging (FedAvg).

    local_models: List of locally trained institution models.
    data_sizes: Number of training records at each institution.

    Returns the updated global model parameters.
    """

    # STEP 1: Calculate the total number of training records
    total_data = sum(data_sizes)

    # STEP 2: Extract model parameters from the first institution
    # These parameters provide the structure for aggregation.
    global_parameters = local_models[0].state_dict()

    # STEP 3: Create an empty dictionary for averaged parameters
    averaged_parameters = {}

    # STEP 4: Process every parameter in the neural network
    for key in global_parameters:

        # Start with a zero tensor having the same shape as the parameter
        averaged_parameters[key] = torch.zeros_like(global_parameters[key])

        # STEP 5: Calculate the weighted average of this parameter
        for model, data_size in zip(local_models, data_sizes):

            # Give each institution a contribution based on its dataset size
            weight = data_size / total_data

            # Add the institution's weighted parameter to the average
            averaged_parameters[key] += (
                model.state_dict()[key] * weight
            )

    # STEP 6: Return the aggregated global parameters
    return averaged_parameters
