"""
engine/rules.py

Purpose:
Encapsulate all reconciliation rules.

Design Principles:
- Pure functions (stateless)
- Config-driven thresholds
- Financial precision safe
- Easily extendable

Rules Covered:
- Rounding mismatch
- Delayed settlement
- Exact match
"""

from decimal import Decimal
from datetime import datetime

from app.config import TOLERANCE, MAX_SETTLEMENT_DELAY_DAYS


# =========================
# HELPERS
# =========================

def to_decimal(value) -> Decimal:
    """Convert numeric value to Decimal safely"""
    return Decimal(str(value)).quantize(Decimal("0.01"))


def date_diff_days(d1: datetime, d2: datetime) -> int:
    """Calculate absolute day difference"""
    return abs((d2 - d1).days)


# =========================
# RULES
# =========================

def is_exact_match(txn_amount, settlement_amount) -> bool:
    """
    Check if amounts match exactly within tolerance.
    """
    txn_amt = to_decimal(txn_amount)
    settle_amt = to_decimal(settlement_amount)

    return abs(txn_amt - settle_amt) <= Decimal(str(TOLERANCE))


def is_rounding_issue(txn_amount, settlement_amount) -> bool:
    """
    Detect rounding mismatch beyond tolerance.
    """
    txn_amt = to_decimal(txn_amount)
    settle_amt = to_decimal(settlement_amount)

    return abs(txn_amt - settle_amt) > Decimal(str(TOLERANCE))


def is_delayed(txn_date: datetime, settlement_date: datetime) -> bool:
    """
    Detect delayed settlement beyond allowed threshold.
    """
    delay_days = date_diff_days(txn_date, settlement_date)
    return delay_days > MAX_SETTLEMENT_DELAY_DAYS


def is_cross_month(txn_date: datetime, settlement_date: datetime) -> bool:
    """
    Detect cross-month settlement (important financial signal).
    """
    return txn_date.month != settlement_date.month


# =========================
# ADVANCED (OPTIONAL BUT INCLUDED 🔥)
# =========================

def classify_amount_difference(txn_amount, settlement_amount) -> str:
    """
    Classify type of mismatch:
    - exact
    - rounding
    - significant
    """
    txn_amt = to_decimal(txn_amount)
    settle_amt = to_decimal(settlement_amount)

    diff = abs(txn_amt - settle_amt)

    if diff == Decimal("0.00"):
        return "exact"

    elif diff <= Decimal(str(TOLERANCE)):
        return "within_tolerance"

    elif diff <= Decimal("1.00"):
        return "rounding_issue"

    else:
        return "significant_mismatch"


def settlement_delay_bucket(txn_date: datetime, settlement_date: datetime) -> str:
    """
    Bucket delays for analytics:
    """
    days = date_diff_days(txn_date, settlement_date)

    if days <= 2:
        return "normal"

    elif days <= 7:
        return "moderate_delay"

    else:
        return "severe_delay"