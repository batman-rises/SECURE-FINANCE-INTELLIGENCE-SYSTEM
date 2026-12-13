import pandas as pd
import numpy as np

def load_data(file_path):
    df = pd.read_csv(file_path)
    return df


def validate_data(df):
    required_columns = [
        "transaction_id",
        "amount",
        "transaction_type",
        "timestamp",
        "sender_account",
        "receiver_account",
        "location",
        "is_fraud"
    ]

    missing_columns = set(required_columns) - set(df.columns)

    if missing_columns:
        raise ValueError(
            f"Missing required columns: {missing_columns}"
        )

    if df[required_columns].isnull().any().any():
        raise ValueError("Dataset contains missing values.")

    if df["transaction_id"].duplicated().any():
        raise ValueError("Duplicate transaction IDs found.")

    if (df["amount"] <= 0).any():
        raise ValueError("Transaction amounts must be positive.")

    if not df["is_fraud"].isin([0, 1]).all():
        raise ValueError("Fraud labels must be either 0 or 1.")

    return df


def engineer_features(df):
    df = df.copy()

    df["timestamp"] = pd.to_datetime(df["timestamp"])

    df["transaction_hour"] = df["timestamp"].dt.hour
    df["transaction_day"] = df["timestamp"].dt.dayofweek

    df["is_night"] = (
        (df["transaction_hour"] >= 22) |
        (df["transaction_hour"] <= 5)
    ).astype(int)

    return df


def encode_categorical_features(df):
    df = df.copy()

    df = pd.get_dummies(
        df,
        columns=["transaction_type", "location"],
        dtype=int
    )

    return df

def split_features_target(df):
    X = df.drop(columns=[
        "transaction_id",
        "timestamp",
        "sender_account",
        "receiver_account",
        "is_fraud"
    ])

    y = df["is_fraud"]

    return X, y


def preprocess_data(file_path):
    df = load_data(file_path)
    df = validate_data(df)
    df = engineer_features(df)
    df = encode_categorical_features(df)

    X, y = split_features_target(df)

    return X, y