
import pandas as pd

from pathlib import Path
from sklearn.model_selection import train_test_split


# STEP 1: Load the original credit-card fraud dataset
data = pd.read_csv("data/raw/creditcard.csv")

# Separate transaction features (X) from fraud labels (y)
X = data.drop("Class", axis=1)
y = data["Class"]


# STEP 2: Split the original dataset into training and testing sets
# 80% will be used for training and 20% for independent evaluation.
# Stratification preserves the fraud-to-legitimate ratio in both sets.
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.20,
    stratify=y,
    random_state=42
)


# STEP 3: Divide the training data among three simulated institutions
# Each institution receives approximately one-third of the training data.
X_a, X_remaining, y_a, y_remaining = train_test_split(
    X_train,
    y_train,
    test_size=2/3,
    stratify=y_train,
    random_state=42
)

X_b, X_c, y_b, y_c = train_test_split(
    X_remaining,
    y_remaining,
    test_size=0.5,
    stratify=y_remaining,
    random_state=42
)


# STEP 4: Create directories for the generated datasets
federated_dir = Path("data/processed/federated")
test_dir = Path("data/processed/test")

federated_dir.mkdir(parents=True, exist_ok=True)
test_dir.mkdir(parents=True, exist_ok=True)


# STEP 5: Save each institution's training dataset
institutions = [
    ("bank_a", X_a, y_a),
    ("bank_b", X_b, y_b),
    ("bank_c", X_c, y_c)
]

for name, features, labels in institutions:

    # Combine transaction features with their actual fraud labels
    institution_data = features.copy()
    institution_data["Class"] = labels

    # Save the institution's local training data
    institution_data.to_csv(
        federated_dir / f"{name}.csv",
        index=False
    )

    # Display the institution's dataset statistics
    print(f"{name}: {len(institution_data)} records")
    print(institution_data["Class"].value_counts())
    print("-" * 30)


# STEP 6: Save the independent test dataset
# This dataset will NOT participate in local model training.
test_data = X_test.copy()
test_data["Class"] = y_test

test_data.to_csv(
    test_dir / "test_data.csv",
    index=False
)

print("Independent test dataset:", len(test_data), "records")
print(test_data["Class"].value_counts())
