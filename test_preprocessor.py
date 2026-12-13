from src.preprocessing.transaction_preprocessor import preprocess_data

file_path = "data/raw/transactions/sample_transactions.csv"

X, y = preprocess_data(file_path)

print("Complete preprocessing pipeline successful!")

print("\nInput features shape:", X.shape)
print("Target shape:", y.shape)

print("\nFraud distribution:")
print(y.value_counts())