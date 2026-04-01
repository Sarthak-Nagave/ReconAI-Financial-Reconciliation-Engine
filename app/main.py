"""
app/main.py

Production-ready Flask API with React (CORS enabled)
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from flask import Flask, jsonify
from flask_cors import CORS
import traceback
import numpy as np

from data.generator import generate_data
from data.preprocessor import preprocess_data
from engine.reconciliation_engine import reconcile
from app.config import HOST, PORT, DEBUG, ENABLE_METRICS
from app.logger import logger
# =========================
# HELPERS
# =========================

def clean_nan_values(obj):
    """Recursively replace NaN with None for JSON serialization"""
    if isinstance(obj, dict):
        return {k: clean_nan_values(v) for k, v in obj.items()}
    elif isinstance(obj, list):
        return [clean_nan_values(item) for item in obj]
    elif isinstance(obj, (float, np.floating)):
        if np.isnan(obj) or np.isinf(obj):
            return None
        return float(obj)
    elif isinstance(obj, (int, np.integer)):
        return int(obj)
    return obj


# =========================
# APP INITIALIZATION
# =========================

app = Flask(__name__)

# ✅ SIMPLE + INDUSTRY SAFE CORS (allow 3000 and 3001 for dev)
CORS(app, origins=["http://localhost:3000", "http://localhost:3001", "http://127.0.0.1:3000", "http://127.0.0.1:3001"], supports_credentials=True)


# =========================
# HEALTH CHECK
# =========================

@app.route("/api/health", methods=["GET"])
def health():
    return jsonify({
        "status": "ok",
        "service": "reconciliation-engine"
    })


# =========================
# MAIN RECONCILIATION API
# =========================

@app.route("/api/reconcile", methods=["GET"])
def run_reconciliation():
    try:
        logger.info("Reconciliation request received")

        # -------------------------
        # 1. Generate synthetic data
        # -------------------------
        transactions, settlements = generate_data()

        logger.info(
            f"Raw data generated | transactions={len(transactions)} | settlements={len(settlements)}"
        )

        # -------------------------
        # 2. Preprocess data
        # -------------------------
        transactions, settlements = preprocess_data(transactions, settlements)

        logger.info(
            f"Data preprocessed | transactions={len(transactions)} | settlements={len(settlements)}"
        )

        # -------------------------
        # 3. Run reconciliation
        # -------------------------
        result = reconcile(transactions, settlements)
        
        # Clean NaN values for JSON serialization
        result = clean_nan_values(result)

        # -------------------------
        # 4. Build response
        # -------------------------
        response = {
            "status": "success",
            "data": result
        }

        if ENABLE_METRICS:
            response["meta"] = {
                "records_processed": len(transactions),
                "records_settlements": len(settlements)
            }

        logger.info("Reconciliation completed successfully")

        return jsonify(response), 200

    except Exception as e:
        logger.error(f"Reconciliation failed | error={str(e)}")
        traceback.print_exc()

        return jsonify({
            "status": "error",
            "message": "Internal server error",
            "details": str(e)
        }), 500


# =========================
# ENTRY POINT
# =========================

if __name__ == "__main__":
    logger.info("Starting Reconciliation Service")

    app.run(
        host=HOST,
        port=PORT,
        debug=DEBUG
    )