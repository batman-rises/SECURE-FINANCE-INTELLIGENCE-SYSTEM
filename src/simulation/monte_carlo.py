
import numpy as np


def simulate_portfolio_losses(loan_data, number_of_simulations=10000):
    """
    Simulate possible financial losses across a loan portfolio
    and generate histogram data for visualisation.
    """

    rng = np.random.default_rng(42)

    # Extract financial risk parameters
    pd_values = loan_data["probability_of_default"].to_numpy()
    lgd_values = loan_data["loss_given_default"].to_numpy()
    ead_values = loan_data["outstanding_amount"].to_numpy()

    # Calculate theoretical Expected Loss
    theoretical_expected_loss = np.sum(
        pd_values * lgd_values * ead_values
    )

    simulated_losses = []

    # Run Monte Carlo simulations
    for _ in range(number_of_simulations):

        # Randomly determine loan defaults
        defaults = rng.binomial(1, pd_values)

        # Calculate total portfolio loss
        total_loss = np.sum(
            defaults * lgd_values * ead_values
        )

        simulated_losses.append(total_loss)

    # Generate histogram using 10 equal-width bins
    frequencies, bin_edges = np.histogram(
        simulated_losses,
        bins=10
    )

    # Prepare chart-friendly histogram data
    loss_distribution = []

    for i in range(len(frequencies)):
        loss_distribution.append({
            "range": (
                f"{bin_edges[i] / 10000000:.2f} - "
                f"{bin_edges[i + 1] / 10000000:.2f} Cr"
            ),
            "frequency": int(frequencies[i])
        })

    # Calculate portfolio risk metrics
    return {
        "number_of_simulations": number_of_simulations,
        "expected_loss": round(float(np.mean(simulated_losses)), 2),
        "theoretical_expected_loss": round(float(theoretical_expected_loss), 2),
        "median_loss": round(float(np.median(simulated_losses)), 2),
        "var_95": round(float(np.percentile(simulated_losses, 95)), 2),
        "var_99": round(float(np.percentile(simulated_losses, 99)), 2),
        "max_simulated_loss": round(float(np.max(simulated_losses)), 2),
        "loss_distribution": loss_distribution,
        "simulated_losses": simulated_losses
    }
