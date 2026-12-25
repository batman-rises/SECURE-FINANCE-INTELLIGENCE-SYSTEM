
from src.simulation.loan_data import generate_loan_data

# Generate 1,000 synthetic loan records
loans = generate_loan_data(1000)

# Display the first five records
print("Sample Loan Records:")
print(loans.head())

# Display NPA statistics
print("\nNPA Statistics:")
print(loans["is_npa"].value_counts())

print("\nTotal Loans:", len(loans))
print("NPA Loans:", loans["is_npa"].sum())
