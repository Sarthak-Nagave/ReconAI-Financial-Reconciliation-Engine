"""
data/preprocessor.py

Purpose:
Clean and normalize transaction & settlement data before reconciliation.

Features:
- Data type normalization
- Date parsing
- Null handling
- Deduplication (optional)
- Sorting & consistency
"""

import pandas as pd


# =========================
# TRANSACTION PREPROCESSING
# =========================

def preprocess_transactions(df: pd.DataFrame) -> pd.DataFrame:

    df = df.copy()

    # Ensure required columns
    required_cols = ["id", "amount", "date", "type"]
    for col in required_cols:
        if col not in df.columns:
            raise ValueError(f"Missing column: {col}")

    # Convert types
    df["amount"] = pd.to_numeric(df["amount"], errors="coerce")
    df["date"] = pd.to_datetime(df["date"], errors="coerce")

    # Fill defaults
    df["type"] = df["type"].fillna("payment")

    # Remove invalid rows
    df = df.dropna(subset=["id", "amount", "date"])

    # Normalize text
    df["type"] = df["type"].str.lower()

    # Sort
    df = df.sort_values("date").reset_index(drop=True)

    return df


# =========================
# SETTLEMENT PREPROCESSING
# =========================

def preprocess_settlements(df: pd.DataFrame) -> pd.DataFrame:

    df = df.copy()

    required_cols = ["id", "amount", "settlement_date", "reference_id"]
    for col in required_cols:
        if col not in df.columns:
            raise ValueError(f"Missing column: {col}")

    # Convert types
    df["amount"] = pd.to_numeric(df["amount"], errors="coerce")
    df["settlement_date"] = pd.to_datetime(df["settlement_date"], errors="coerce")

    # Remove invalid rows
    df = df.dropna(subset=["id", "amount", "settlement_date", "reference_id"])

    # Sort
    df = df.sort_values("settlement_date").reset_index(drop=True)

    return df


# =========================
# MASTER PIPELINE
# =========================

def preprocess_data(transactions: pd.DataFrame, settlements: pd.DataFrame):
    """
    Full preprocessing pipeline
    """

    txn_clean = preprocess_transactions(transactions)
    settle_clean = preprocess_settlements(settlements)

    return txn_clean, settle_clean