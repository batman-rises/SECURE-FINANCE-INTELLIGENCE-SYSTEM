
from src.simulation.loan_data import generate_loan_data
from src.simulation.npa_analysis import analyse_npa_risk


# Generate the synthetic loan portfolio
loans = generate_loan_data(1000)

# Analyse institutional NPA risk
results = analyse_npa_risk(loans)

# Display the analysis
print("NPA Risk Analysis Results")

for metric, value in results.items():
    print(f"{metric}: {value}")
