"""
app/logger.py

Purpose:
Centralized logging system for the reconciliation engine.

Features:
- Config-driven log levels
- Console + file logging
- Structured log format
- Singleton logger instance
"""

import logging
import os
from logging.handlers import RotatingFileHandler

from app.config import LOG_LEVEL, ENABLE_LOGGING


# =========================
# LOG FORMAT
# =========================

LOG_FORMAT = "%(asctime)s | %(levelname)s | %(name)s | %(message)s"
DATE_FORMAT = "%Y-%m-%d %H:%M:%S"


# =========================
# LOGGER SETUP
# =========================

def setup_logger(name: str = "reconciliation") -> logging.Logger:

    logger = logging.getLogger(name)

    if logger.handlers:
        return logger  # Prevent duplicate handlers

    if not ENABLE_LOGGING:
        logger.disabled = True
        return logger

    logger.setLevel(getattr(logging, LOG_LEVEL.upper(), logging.INFO))

    formatter = logging.Formatter(LOG_FORMAT, datefmt=DATE_FORMAT)

    # -------------------------
    # Console Handler
    # -------------------------
    console_handler = logging.StreamHandler()
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)

    # -------------------------
    # File Handler (Rotating)
    # -------------------------
    os.makedirs("logs", exist_ok=True)

    file_handler = RotatingFileHandler(
        "logs/app.log",
        maxBytes=5 * 1024 * 1024,  # 5 MB
        backupCount=3
    )
    file_handler.setFormatter(formatter)
    logger.addHandler(file_handler)

    logger.propagate = False

    return logger


# =========================
# GLOBAL LOGGER INSTANCE
# =========================

logger = setup_logger()


# =========================
# HELPER LOG FUNCTIONS (CLEAN USAGE)
# =========================

def log_info(message: str, **kwargs):
    logger.info(_format_message(message, kwargs))


def log_warning(message: str, **kwargs):
    logger.warning(_format_message(message, kwargs))


def log_error(message: str, **kwargs):
    logger.error(_format_message(message, kwargs))


def log_debug(message: str, **kwargs):
    logger.debug(_format_message(message, kwargs))


# =========================
# STRUCTURED LOG FORMATTER
# =========================

def _format_message(message: str, context: dict) -> str:
    """
    Convert structured context into log string
    Example:
    log_info("Mismatch detected", txn_id="T1", amount=100)
    """
    if not context:
        return message

    context_str = " | ".join(f"{k}={v}" for k, v in context.items())
    return f"{message} | {context_str}"


# =========================
# DEBUG / TEST
# =========================

if __name__ == "__main__":
    log_info("System started")
    log_debug("Debugging mode enabled", module="logger")
    log_warning("Potential mismatch detected", txn_id="T123")
    log_error("Critical failure", error="Sample error")