"""
data/schemas.py

Purpose:
Define strict schemas for transactions and settlements.

Features:
- Type safety using dataclasses
- Validation logic
- Conversion helpers (dict <-> object)
- Production-ready structure
"""

from dataclasses import dataclass, asdict
from datetime import datetime
from typing import Optional


# =========================
# BASE VALIDATION ERROR
# =========================

class SchemaValidationError(Exception):
    pass


# =========================
# TRANSACTION SCHEMA
# =========================

@dataclass
class Transaction:
    id: str
    amount: float
    date: datetime
    type: str = "payment"
    reference_id: Optional[str] = None

    def validate(self):
        if not self.id:
            raise SchemaValidationError("Transaction ID is required")

        if not isinstance(self.amount, (int, float)):
            raise SchemaValidationError("Amount must be numeric")

        if self.type not in ["payment", "refund"]:
            raise SchemaValidationError(f"Invalid transaction type: {self.type}")

        if self.type == "refund" and not self.reference_id:
            raise SchemaValidationError("Refund must have reference_id")

        if not isinstance(self.date, datetime):
            raise SchemaValidationError("Invalid date format")

    def to_dict(self):
        return asdict(self)

    @staticmethod
    def from_dict(data: dict):
        txn = Transaction(
            id=data["id"],
            amount=data["amount"],
            date=data["date"],
            type=data.get("type", "payment"),
            reference_id=data.get("reference_id")
        )
        txn.validate()
        return txn


# =========================
# SETTLEMENT SCHEMA
# =========================

@dataclass
class Settlement:
    id: str
    amount: float
    settlement_date: datetime
    reference_id: str

    def validate(self):
        if not self.id:
            raise SchemaValidationError("Settlement ID is required")

        if not isinstance(self.amount, (int, float)):
            raise SchemaValidationError("Amount must be numeric")

        if not self.reference_id:
            raise SchemaValidationError("Settlement must reference a transaction")

        if not isinstance(self.settlement_date, datetime):
            raise SchemaValidationError("Invalid settlement_date format")

    def to_dict(self):
        return asdict(self)

    @staticmethod
    def from_dict(data: dict):
        settlement = Settlement(
            id=data["id"],
            amount=data["amount"],
            settlement_date=data["settlement_date"],
            reference_id=data["reference_id"]
        )
        settlement.validate()
        return settlement


# =========================
# BULK VALIDATION HELPERS
# =========================

def validate_transactions(transactions: list):
    validated = []
    for txn in transactions:
        obj = Transaction.from_dict(txn)
        validated.append(obj)
    return validated


def validate_settlements(settlements: list):
    validated = []
    for st in settlements:
        obj = Settlement.from_dict(st)
        validated.append(obj)
    return validated


# =========================
# DEBUG / TEST
# =========================

if __name__ == "__main__":
    from datetime import datetime

    sample_txn = {
        "id": "T1",
        "amount": 500.0,
        "date": datetime.now(),
        "type": "payment"
    }

    sample_settlement = {
        "id": "S1",
        "amount": 500.0,
        "settlement_date": datetime.now(),
        "reference_id": "T1"
    }

    txn = Transaction.from_dict(sample_txn)
    st = Settlement.from_dict(sample_settlement)

    print("Transaction:", txn.to_dict())
    print("Settlement:", st.to_dict())