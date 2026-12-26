import numpy as np


def simulate_portfolio_losses(loan_data, number_of_simulations=10000):
    """
    Simulate possible financial losses across a loan portfolio.

    Each simulation randomly determines which loans default
    and calculates the resulting financial loss.
    """

    rng = np.random.default_rng(42)

    # Extract the financial risk parameters from the dataset
    pd_values = loan_data["probability_of_default"].to_numpy()
    lgd_values = loan_data["loss_given_default"].to_numpy()
    ead_values = loan_data["outstanding_amount"].to_numpy()

    # Calculate theoretical Expected Loss
    theoretical_expected_loss = np.sum(
        pd_values * lgd_values * ead_values
    )

    simulated_losses = []

    # Run the Monte Carlo simulations
    for _ in range(number_of_simulations):

        # Randomly determine whether each loan defaults
        defaults = rng.binomial(1, pd_values)

        # Calculate the total loss for this simulation
        total_loss = np.sum(
            defaults * lgd_values * ead_values
        )

        simulated_losses.append(total_loss)

    # Calculate portfolio risk metrics
    return {
        "number_of_simulations": number_of_simulations,
        "expected_loss": round(float(np.mean(simulated_losses)), 2),
        "theoretical_expected_loss": round(float(theoretical_expected_loss), 2),
        "median_loss": round(float(np.median(simulated_losses)), 2),
        "var_95": round(float(np.percentile(simulated_losses, 95)), 2),
        "var_99": round(float(np.percentile(simulated_losses, 99)), 2),
        "max_simulated_loss": round(float(np.max(simulated_losses)), 2),
        "simulated_losses": simulated_losses
    }