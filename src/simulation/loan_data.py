

import numpy as np
import pandas as pd


def generate_loan_data(number_of_loans=1000):
    """
    Generate synthetic loan records for SFIS risk simulation.
    """

    # Generate reproducible synthetic loan data
    rng = np.random.default_rng(42)

    # Assign a unique ID to every loan
    loan_ids = [
        f"LOAN_{i + 1:04d}"
        for i in range(number_of_loans)
    ]

    # Generate sanctioned loan amounts
    sanctioned_amounts = rng.integers(
        50000, 1000000, size=number_of_loans
    )

    # Generate outstanding amounts
    outstanding_amounts = np.array([
        rng.uniform(0.1, 1.0) * amount
        for amount in sanctioned_amounts
    ])

    # Generate the number of overdue days
    overdue_days = rng.integers(
        0, 181, size=number_of_loans
    )

    # Simplified demonstration rule:
    # A loan overdue for more than 90 days is classified as NPA
    npa_status = (overdue_days > 90).astype(int)

        # Synthetic risk assumptions for each loan
    probability_of_default = rng.uniform(
        0.01, 0.20, size=number_of_loans
    ).round(4)

    loss_given_default = rng.uniform(
        0.20, 0.70, size=number_of_loans
    ).round(4)

    # Create a structured DataFrame
    loan_data = pd.DataFrame({
        "loan_id": loan_ids,
        "sanctioned_amount": sanctioned_amounts,
        "outstanding_amount": outstanding_amounts.round(2),
        "overdue_days": overdue_days,
        "is_npa": npa_status,
        "probability_of_default": probability_of_default,
        "loss_given_default": loss_given_default
    })

    return loan_data
