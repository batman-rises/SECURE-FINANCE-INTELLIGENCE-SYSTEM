from src.simulation.loan_data import generate_loan_data
from src.simulation.monte_carlo import simulate_portfolio_losses


# Generate the synthetic loan portfolio
loan_data = generate_loan_data(1000)

# Run 10,000 Monte Carlo simulations
results = simulate_portfolio_losses(
    loan_data,
    number_of_simulations=10000
)

# Display the results
print("\nMONTE CARLO FINANCIAL RISK SIMULATION")
print("-" * 45)

for metric, value in results.items():
    if metric != "simulated_losses":
        print(f"{metric}: {value}")