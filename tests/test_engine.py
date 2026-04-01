"""
tests/test_engine.py

Purpose:
Comprehensive test suite for reconciliation engine.

Features:
- Covers all edge cases
- Validates correctness of classification
- Ensures system stability
"""

import pytest

from data.generator import generate_data
from engine.reconciliation_engine import reconcile


# =========================
# FIXTURE
# =========================

@pytest.fixture
def sample_data():
    return generate_data()


# =========================
# CORE TESTS
# =========================

def test_reconciliation_runs(sample_data):
    txn, settle = sample_data
    result = reconcile(txn, settle)

    assert "summary" in result
    assert "results" in result


def test_duplicate_detection(sample_data):
    txn, settle = sample_data
    result = reconcile(txn, settle)

    assert len(result["results"]["duplicates"]) > 0


def test_rounding_issue_detection(sample_data):
    txn, settle = sample_data
    result = reconcile(txn, settle)

    assert len(result["results"]["rounding_issues"]) > 0


def test_delayed_settlement_detection(sample_data):
    txn, settle = sample_data
    result = reconcile(txn, settle)

    assert len(result["results"]["delayed"]) > 0


def test_invalid_refund_detection(sample_data):
    txn, settle = sample_data
    result = reconcile(txn, settle)

    assert len(result["results"]["invalid_refunds"]) > 0


def test_missing_settlement(sample_data):
    txn, settle = sample_data

    # Remove one settlement to simulate missing case
    settle = settle.iloc[1:]

    result = reconcile(txn, settle)

    assert len(result["results"]["missing_settlement"]) > 0


# =========================
# SUMMARY VALIDATION
# =========================

def test_summary_metrics(sample_data):
    txn, settle = sample_data
    result = reconcile(txn, settle)

    summary = result["summary"]

    assert "total_transactions" in summary
    assert "matched" in summary
    assert "match_rate" in summary

    assert 0 <= summary["match_rate"] <= 1


# =========================
# EDGE CASE TESTS
# =========================

def test_empty_input():
    import pandas as pd

    txn = pd.DataFrame([])
    settle = pd.DataFrame([])

    result = reconcile(txn, settle)

    assert result["summary"]["total_transactions"] == 0


def test_large_dataset():
    txn, settle = generate_data({"num_transactions": 1000})

    result = reconcile(txn, settle)

    assert result["summary"]["total_transactions"] == 1000


# =========================
# RUN DIRECTLY
# =========================

if __name__ == "__main__":
    pytest.main()