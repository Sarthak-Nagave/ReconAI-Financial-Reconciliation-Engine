"""
app/config.py

Purpose:
Central configuration management for reconciliation system.

Features:
- Environment-based configs
- Strong defaults
- Easy override
- Production-ready structure
"""

import os
from dataclasses import dataclass


# =========================
# BASE CONFIG CLASS
# =========================

@dataclass(frozen=True)
class BaseConfig:
    # Financial rules
    TOLERANCE: float = 0.01  # allowed rounding diff
    MAX_SETTLEMENT_DELAY_DAYS: int = 2

    # Data generation defaults
    DEFAULT_NUM_TRANSACTIONS: int = 100
    RANDOM_SEED: int = 42

    # System behavior
    ENABLE_LOGGING: bool = True
    LOG_LEVEL: str = "INFO"

    # API settings
    HOST: str = "0.0.0.0"
    PORT: int = 5000
    DEBUG: bool = False

    # Performance / limits
    MAX_RECORDS: int = 100000
    BATCH_SIZE: int = 1000

    # Feature flags (future scalability)
    ENABLE_ADVANCED_VALIDATIONS: bool = True
    ENABLE_METRICS: bool = True


# =========================
# ENV-SPECIFIC CONFIGS
# =========================

@dataclass(frozen=True)
class DevelopmentConfig(BaseConfig):
    DEBUG: bool = True
    LOG_LEVEL: str = "DEBUG"


@dataclass(frozen=True)
class ProductionConfig(BaseConfig):
    DEBUG: bool = False
    LOG_LEVEL: str = "WARNING"


@dataclass(frozen=True)
class TestingConfig(BaseConfig):
    DEBUG: bool = True
    LOG_LEVEL: str = "DEBUG"
    DEFAULT_NUM_TRANSACTIONS: int = 20


# =========================
# CONFIG LOADER
# =========================

def get_config():
    env = os.getenv("ENV", "development").lower()

    if env == "production":
        return ProductionConfig()

    elif env == "testing":
        return TestingConfig()

    return DevelopmentConfig()


# =========================
# SINGLETON INSTANCE
# =========================

config = get_config()


# =========================
# DIRECT ACCESS (CLEAN USAGE)
# =========================

TOLERANCE = config.TOLERANCE
MAX_SETTLEMENT_DELAY_DAYS = config.MAX_SETTLEMENT_DELAY_DAYS

ENABLE_LOGGING = config.ENABLE_LOGGING
LOG_LEVEL = config.LOG_LEVEL

HOST = config.HOST
PORT = config.PORT
DEBUG = config.DEBUG

ENABLE_ADVANCED_VALIDATIONS = config.ENABLE_ADVANCED_VALIDATIONS
ENABLE_METRICS = config.ENABLE_METRICS