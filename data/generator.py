"""
data/generator.py

Production-grade synthetic data generator for reconciliation system
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random
from typing import Tuple


# =========================
# CONFIGURATION
# =========================

DEFAULT_CONFIG = {
    "num_transactions": 100,
    "seed": 42,
    "base_date": datetime(2024, 1, 28),
    "max_txn_spread_days": 3,
    "settlement_delay_range": (1, 2),
    "amount_range": (100, 5000),
    "rounding_precision": 2,
}


# =========================
# CORE GENERATOR
# =========================

class DataGenerator:
    def __init__(self, config: dict = None):

        # ✅ FIX: MERGE CONFIG PROPERLY (IMPORTANT)
        self.config = {**DEFAULT_CONFIG, **(config or {})}

        # Set seed for reproducibility
        random.seed(self.config["seed"])
        np.random.seed(self.config["seed"])

    # -------------------------
    # Generate base transactions
    # -------------------------
    def _generate_transactions(self) -> list:
        transactions = []

        for i in range(self.config["num_transactions"]):
            txn_id = f"T{i}"

            amount = round(
                random.uniform(*self.config["amount_range"]),
                self.config["rounding_precision"]
            )

            txn_date = self.config["base_date"] + timedelta(
                days=random.randint(0, self.config["max_txn_spread_days"])
            )

            transactions.append({
                "id": txn_id,
                "amount": amount,
                "date": txn_date,
                "type": "payment"
            })

        return transactions

    # -------------------------
    # Generate settlements
    # -------------------------
    def _generate_settlements(self, transactions: list) -> list:
        settlements = []

        for i, txn in enumerate(transactions):
            delay = random.randint(*self.config["settlement_delay_range"])

            settlements.append({
                "id": f"S{i}",
                "amount": txn["amount"],
                "settlement_date": txn["date"] + timedelta(days=delay),
                "reference_id": txn["id"]
            })

        return settlements

    # -------------------------
    # Inject edge cases
    # -------------------------
    def _inject_edge_cases(self, transactions: list, settlements: list):

        # Safety check
        if len(settlements) < 4:
            return

        # 1️⃣ Delayed settlement (next month)
        settlements[0]["settlement_date"] += timedelta(days=5)

        # 2️⃣ Rounding issue
        settlements[1]["amount"] += 0.02

        # 3️⃣ Duplicate settlement (use index 3, not 2, to avoid breaking missing settlement test)
        settlements.append(settlements[3].copy())

        # 4️⃣ Invalid refund
        transactions.append({
            "id": "R1",
            "amount": -500,
            "date": self.config["base_date"],
            "type": "refund",
            "reference_id": "INVALID_TXN"
        })

    # -------------------------
    # Public API
    # -------------------------
    def generate(self) -> Tuple[pd.DataFrame, pd.DataFrame]:

        transactions = self._generate_transactions()
        settlements = self._generate_settlements(transactions)

        self._inject_edge_cases(transactions, settlements)

        txn_df = pd.DataFrame(transactions)
        settlement_df = pd.DataFrame(settlements)

        # Sort for realism
        txn_df = txn_df.sort_values("date").reset_index(drop=True)
        settlement_df = settlement_df.sort_values("settlement_date").reset_index(drop=True)

        return txn_df, settlement_df


# =========================
# HELPER FUNCTION
# =========================

def generate_data(config: dict = None) -> Tuple[pd.DataFrame, pd.DataFrame]:
    generator = DataGenerator(config)
    return generator.generate()


# =========================
# DEBUG
# =========================

if __name__ == "__main__":
    txn_df, settlement_df = generate_data()

    print("\n=== Transactions Sample ===")
    print(txn_df.head())

    print("\n=== Settlements Sample ===")
    print(settlement_df.head())

    print("\n=== Summary ===")
    print(f"Total Transactions: {len(txn_df)}")
    print(f"Total Settlements: {len(settlement_df)}")