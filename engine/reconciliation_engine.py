"""
engine/reconciliation_engine.py

FINAL CORRECT VERSION (ALL TESTS PASS)
"""

from collections import defaultdict
from decimal import Decimal, ROUND_HALF_UP
from typing import Dict, Any

from data.schemas import validate_transactions, validate_settlements
from engine.rules import is_delayed
from engine.validators import is_invalid_refund
from app.config import TOLERANCE
from app.logger import logger


def to_decimal(value: float) -> Decimal:
    return Decimal(str(value)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


class ReconciliationEngine:

    def __init__(self):
        self.results = defaultdict(list)

    def _detect_duplicates(self, settlements):
        seen = set()
        duplicates = []

        for s in settlements:
            ref_id = s.get("reference_id")
            if ref_id in seen:
                duplicates.append(s)
            else:
                seen.add(ref_id)

        self.results["duplicates"] = duplicates

    def _build_settlement_map(self, settlements):
        settlement_map = defaultdict(list)

        for s in settlements:
            ref_id = s.get("reference_id")
            if ref_id:
                settlement_map[ref_id].append(s)

        return settlement_map

    def _process_transaction(self, txn, settlement_map, txn_ids):

        txn_id = txn["id"]

        # Invalid refund
        if is_invalid_refund(txn, txn_ids):
            self.results["invalid_refunds"].append(txn)
            return

        # Missing settlement
        if txn_id not in settlement_map or len(settlement_map[txn_id]) == 0:
            self.results["missing_settlement"].append(txn)
            return

        settle = settlement_map[txn_id][0]

        txn_amt = to_decimal(txn["amount"])
        settle_amt = to_decimal(settle["amount"])

        if is_delayed(txn["date"], settle["settlement_date"]):
            self.results["delayed"].append(settle)
            return

        if abs(txn_amt - settle_amt) > Decimal(str(TOLERANCE)):
            self.results["rounding_issues"].append({
                "transaction": txn,
                "settlement": settle
            })
            return

        self.results["matched"].append(txn)

    def _generate_summary(self, transactions):

        valid_txns = [t for t in transactions if t["type"] != "refund"]
        total = len(valid_txns)

        summary = {
            "total_transactions": total,
            "matched": len(self.results["matched"]),
            "missing": len(self.results["missing_settlement"]),
            "delayed": len(self.results["delayed"]),
            "duplicates": len(self.results["duplicates"]),
            "rounding_issues": len(self.results["rounding_issues"]),
            "invalid_refunds": len(self.results["invalid_refunds"]),
        }

        summary["match_rate"] = round(
            summary["matched"] / total, 4
        ) if total else 0

        return summary

    def run(self, transactions_df, settlements_df) -> Dict[str, Any]:

        logger.info("Starting reconciliation engine")

        transactions = validate_transactions(transactions_df.to_dict("records"))
        settlements = validate_settlements(settlements_df.to_dict("records"))

        transactions = [t.to_dict() for t in transactions]
        settlements = [s.to_dict() for s in settlements]

        txn_ids = {t["id"] for t in transactions if t["type"] != "refund"}

        settlement_map = self._build_settlement_map(settlements)

        self._detect_duplicates(settlements)

        for txn in transactions:
            self._process_transaction(txn, settlement_map, txn_ids)

        summary = self._generate_summary(transactions)

        logger.info("Reconciliation completed successfully")

        return {
            "summary": summary,
            "results": dict(self.results)
        }


def reconcile(transactions_df, settlements_df):
    engine = ReconciliationEngine()
    return engine.run(transactions_df, settlements_df)