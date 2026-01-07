"""
config.py - Configuration Settings for DSS Application
"""

import os
from pathlib import Path

# ============================================================================
# Application Settings
# ============================================================================

APP_NAME = "Decision Support System - MCDA Methods"
APP_VERSION = "1.0.0"
APP_AUTHOR = "DSS Development Team"

# ============================================================================
# Desktop Application Settings
# ============================================================================

# Window
WINDOW_WIDTH = 1400
WINDOW_HEIGHT = 900
WINDOW_TITLE = APP_NAME

# GUI Theme
THEME_PRIMARY_COLOR = "#2196F3"
THEME_SECONDARY_COLOR = "#FFC107"
THEME_SUCCESS_COLOR = "#4CAF50"
THEME_ERROR_COLOR = "#F44336"
THEME_WARNING_COLOR = "#FF9800"

# Font
FONT_FAMILY = "Arial"
FONT_SIZE_NORMAL = 10
FONT_SIZE_LARGE = 12
FONT_SIZE_TITLE = 14

# ============================================================================
# DSS Configuration
# ============================================================================

# Default values
DEFAULT_NUM_CRITERIA = 3
DEFAULT_NUM_ALTERNATIVES = 3
DEFAULT_NORMALIZATION = "min-max"
DEFAULT_WEIGHTING = "manual"

# Limits
MIN_CRITERIA = 2
MAX_CRITERIA = 20
MIN_ALTERNATIVES = 2
MAX_ALTERNATIVES = 20

# Normalization methods
NORMALIZATION_METHODS = [
    "min-max",
    "linear-sum",
    "vector"
]

# Weighting methods
WEIGHTING_METHODS = [
    "manual",
    "entropy",
    "ahp"
]

# MCDA Methods
MCDA_METHODS = [
    "SAW",
    "TOPSIS",
    "VIKOR",
    "PROMETHEE",
    "SMART",
    "Exponential",
    "AHP",
    "Profile Matching"
]

# Criterion types
CRITERION_TYPES = ["benefit", "cost"]

# ============================================================================
# Calculation Settings
# ============================================================================

# Numerical precision
DECIMAL_PLACES = 6
EPSILON = 1e-10  # Small value to avoid division by zero

# VIKOR parameter
VIKOR_V_PARAMETER = 0.5  # Range: [0, 1]
# 0 = minimize maximum regret
# 1 = maximize group utility
# 0.5 = balanced

# Exponential parameter
EXPONENTIAL_ALPHA = 2.0  # Sensitivity parameter

# AHP Consistency Ratio Threshold
AHP_CR_THRESHOLD = 0.10

# Random Index (RI) for AHP
AHP_RANDOM_INDEX = {
    1: 0.00,
    2: 0.00,
    3: 0.58,
    4: 0.90,
    5: 1.12,
    6: 1.24,
    7: 1.32,
    8: 1.41,
    9: 1.45,
    10: 1.49,
}

# ============================================================================
# File Paths
# ============================================================================

# Base directory
BASE_DIR = Path(__file__).parent.parent

# Data directory
DATA_DIR = BASE_DIR / "data"
DATA_DIR.mkdir(exist_ok=True)

# Results directory
RESULTS_DIR = BASE_DIR / "results"
RESULTS_DIR.mkdir(exist_ok=True)

# Logs directory
LOGS_DIR = BASE_DIR / "logs"
LOGS_DIR.mkdir(exist_ok=True)

# ============================================================================
# Export Settings
# ============================================================================

# Excel export
EXCEL_EXPORT_FORMAT = ".xlsx"
EXCEL_SHEET_NAMES = {
    "summary": "Summary",
    "input": "Input Data",
    "results": "Results",
    "calculations": "Detailed Calculations"
}

# Default export filename
DEFAULT_EXPORT_FILENAME = "dss_results.xlsx"

# ============================================================================
# Logging Settings
# ============================================================================

LOG_LEVEL = "INFO"
LOG_FORMAT = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
LOG_FILE = LOGS_DIR / "dss.log"
LOG_MAX_BYTES = 10485760  # 10MB
LOG_BACKUP_COUNT = 5

# ============================================================================
# Web Application Settings
# ============================================================================

# Flask
FLASK_HOST = "127.0.0.1"
FLASK_PORT = 5000
FLASK_DEBUG = True
FLASK_SECRET_KEY = "your-secret-key-change-in-production"

# Database (if using)
DATABASE_URL = "sqlite:///dss.db"

# Upload
MAX_UPLOAD_SIZE = 16 * 1024 * 1024  # 16MB

# ============================================================================
# Advanced Settings (Usually don't change)
# ============================================================================

# Validation
VALIDATE_INPUTS = True
VALIDATE_OUTPUTS = True

# Performance
ENABLE_CACHING = True
CACHE_TIMEOUT = 3600  # 1 hour

# Debugging
DEBUG_MODE = False
VERBOSE_LOGGING = False

# ============================================================================
# Function to get config value
# ============================================================================

def get_config(key: str, default=None):
    """
    Get configuration value
    
    Usage:
        from config import get_config
        num_criteria = get_config('DEFAULT_NUM_CRITERIA')
    """
    return globals().get(key, default)


def update_config(key: str, value):
    """
    Update configuration value at runtime
    
    Usage:
        from config import update_config
        update_config('DEBUG_MODE', True)
    """
    globals()[key] = value


if __name__ == "__main__":
    # Print all configuration
    import pprint
    
    config_dict = {k: v for k, v in globals().items() 
                  if not k.startswith('_') and k.isupper()}
    
    print("=" * 80)
    print("DSS APPLICATION CONFIGURATION")
    print("=" * 80)
    pprint.pprint(config_dict)

