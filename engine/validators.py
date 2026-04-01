"""
engine/validators.py

Purpose:
Validation layer for business rules and data integrity.

Design Principles:
- Stateless validation functions
- Clear separation from reconciliation logic
- Fail-fast + safe handling
- Extendable for future rules

Validations Covered:
- Invalid refunds
- Negative payments
- Missing references
- Data consistency checks
"""

from typing import Set, Dict, Any


# =========================
# CORE VALIDATORS
# =========================

def is_invalid_refund(txn: Dict[str, Any], txn_ids: Set[str]) -> bool:
    """
    A refund must reference a valid original transaction.
    """
    if txn.get("type") == "refund":
        ref_id = txn.get("reference_id")
        return ref_id not in txn_ids
    return False


def is_negative_payment(txn: Dict[str, Any]) -> bool:
    """
    Payments should not have negative amounts.
    """
    return txn.get("type") == "payment" and txn.get("amount", 0) < 0


def is_missing_reference(settlement: Dict[str, Any]) -> bool:
    """
    Settlement must have a reference_id.
    """
    return not settlement.get("reference_id")


def is_orphan_settlement(settlement: Dict[str, Any], txn_ids: Set[str]) -> bool:
    """
    Settlement exists but no matching transaction.
    """
    return settlement.get("reference_id") not in txn_ids


# =========================
# ADVANCED VALIDATIONS 🔥
# =========================

def is_amount_zero(txn: Dict[str, Any]) -> bool:
    """
    Zero amount transactions are suspicious.
    """
    return txn.get("amount") == 0


def is_future_dated(txn: Dict[str, Any], current_date) -> bool:
    """
    Transactions in the future are invalid.
    """
    return txn.get("date") > current_date


def is_duplicate_transaction(txn: Dict[str, Any], seen_ids: Set[str]) -> bool:
    """
    Detect duplicate transaction IDs.
    """
    txn_id = txn.get("id")
    if txn_id in seen_ids:
        return True
    seen_ids.add(txn_id)
    return False


def validate_settlement_amount_consistency(txn: Dict, settlement: Dict) -> bool:
    """
    Check if settlement amount is wildly inconsistent.
    (beyond expected tolerance)
    """
    txn_amt = txn.get("amount", 0)
    settle_amt = settlement.get("amount", 0)

    return abs(txn_amt - settle_amt) > (txn_amt * 0.5)  # >50% difference


# =========================
# BULK VALIDATION PIPELINE
# =========================

def run_pre_validations(transactions, settlements):
    """
    Run validations before reconciliation.
    Returns structured validation errors.
    """

    errors = {
        "invalid_refunds": [],
        "negative_payments": [],
        "missing_references": [],
        "orphan_settlements": []
    }

    txn_ids = {t["id"] for t in transactions}

    # Validate transactions
    for txn in transactions:
        if is_invalid_refund(txn, txn_ids):
            errors["invalid_refunds"].append(txn)

        if is_negative_payment(txn):
            errors["negative_payments"].append(txn)

    # Validate settlements
    for st in settlements:
        if is_missing_reference(st):
            errors["missing_references"].append(st)

        if is_orphan_settlement(st, txn_ids):
            errors["orphan_settlements"].append(st)

    return errors