# Stock Long-Term Indicators - Configuration Template
# Copy this file as: config_longterm.py
# Import it in Stock_LongTerm_Indicators.py

# ==================== DATABASE CONFIGURATION ====================
# PostgreSQL Database Credentials

DATABASE = {
    'host': 'localhost',           # PostgreSQL server host
    'port': 5432,                  # PostgreSQL server port
    'database': 'postgres',        # Database name
    'user': 'postgres',            # Database user
    'password': 'your_password',   # ← UPDATE WITH YOUR PASSWORD
}

# ==================== DHAN API CONFIGURATION ====================
# Dhan Trading Platform Credentials
# Get from: https://dhanhq.co/

DHAN = {
    'client_code': '1101185795',   # ← UPDATE WITH YOUR CLIENT CODE
    'token_id': 'your_token_id',   # ← UPDATE WITH YOUR TOKEN ID
}

# ==================== DATA FETCH CONFIGURATION ====================
# Historical Data Settings

DATA_FETCH = {
    'days_back': 365,              # Number of days of historical data to fetch
    'rate_limit_delay': 0.5,       # Delay between API calls (seconds) to avoid throttling
    'batch_size': 50,              # Number of symbols to process before printing progress
}

# ==================== INDICATOR CONFIGURATION ====================
# Technical Indicator Parameters

INDICATORS = {
    # Daily Indicators
    'daily': {
        'rsi_period': 14,          # RSI period
        'ema_fast_period': 100,    # Fast EMA period
        'ema_slow_period': 200,    # Slow EMA period
    },

    # Weekly Indicators (calculated from resampled weekly data)
    'weekly': {
        'rsi_period': 14,          # RSI period
        'ema_fast_period': 5,      # Fast EMA period
        'ema_mid_period': 21,      # Mid EMA period
        'bb_period': 21,           # Bollinger Bands period
        'bb_std_dev': 2,           # Bollinger Bands standard deviation
        'volume_ema_period': 5,    # Volume EMA period
    },

    # Monthly Indicators (calculated from resampled monthly data)
    'monthly': {
        'rsi_period': 14,          # RSI period
        'ema_period': 5,           # EMA period
        'volume_ema_period': 5,    # Volume EMA period
    },
}

# ==================== OUTPUT CONFIGURATION ====================
# Results and Logging

OUTPUT = {
    'table_name': 'stock_longterm',    # PostgreSQL table name
    'verbose': True,                    # Enable verbose output
    'log_progress_every': 50,          # Print progress every N symbols
    'save_failed_symbols': True,       # Save list of symbols that failed
    'failed_symbols_file': 'failed_symbols.txt',
}

# ==================== RETRY CONFIGURATION ====================
# Error Handling and Retries

RETRY = {
    'max_retries': 3,              # Maximum retry attempts for API calls
    'retry_delay': 2,              # Delay before retry (seconds)
    'timeout': 30,                 # API call timeout (seconds)
}

# ==================== NOTIFICATION SETTINGS ====================
# Optional: Email notifications on completion

NOTIFICATIONS = {
    'enabled': False,
    'email': 'your_email@example.com',
    'smtp_server': 'smtp.gmail.com',
    'smtp_port': 587,
    'use_tls': True,
    'username': 'your_email@example.com',
    'password': 'your_app_password',
}

# ==================== FILTER SETTINGS ====================
# Filter which symbols to process

FILTERS = {
    'enabled': False,                    # Enable/disable filtering
    'nse_index': None,                   # Filter by NSE index (e.g., 'NIFTY_50')
    'sector': None,                      # Filter by sector (e.g., 'Information Technology')
    'tag1': None,                        # Filter by tag1 (e.g., 'ACTIVE')
    'exclude_symbols': [],               # List of symbols to exclude
    'include_only': None,                # If set, process only these symbols
}

# Example filter configurations:
# FILTERS = {
#     'enabled': True,
#     'nse_index': 'NIFTY_50',  # Only process NIFTY 50 stocks
# }
#
# FILTERS = {
#     'enabled': True,
#     'sector': 'Information Technology',  # Only process IT sector
# }
#
# FILTERS = {
#     'enabled': True,
#     'exclude_symbols': ['INFY', 'TCS'],  # Skip these symbols
# }

# ==================== SCHEDULING CONFIGURATION ====================
# For automated scheduling (if implemented)

SCHEDULE = {
    'enabled': False,                    # Enable automated scheduling
    'frequency': 'daily',                # 'hourly', 'daily', 'weekly'
    'time': '17:00',                     # HH:MM format (24-hour)
    'timezone': 'IST',                   # Timezone
}

# ==================== TESTING & DEBUG ====================
# Development and testing settings

DEBUG = {
    'enabled': False,                    # Enable debug mode
    'dry_run': False,                    # Don't write to database, just simulate
    'limit_symbols': None,               # Limit processing to N symbols (None = all)
    'test_symbols': ['RELIANCE', 'TCS'], # Test with specific symbols first
}

# Example debug configuration:
# DEBUG = {
#     'enabled': True,
#     'dry_run': False,
#     'limit_symbols': 10,               # Process only first 10 symbols
#     'test_symbols': ['RELIANCE'],      # Test with RELIANCE first
# }

# ==================== USAGE ====================
# To use this configuration file:
#
# 1. Save this as: config_longterm.py
# 2. Update all credentials marked with ← UPDATE
# 3. In Stock_LongTerm_Indicators.py, add at the top:
#    from config_longterm import *
# 4. Replace hardcoded values with variables from this config
#
# Example in main script:
#    DB_CONFIG = DATABASE
#    DHAN_CLIENT_CODE = DHAN['client_code']
#    DHAN_TOKEN_ID = DHAN['token_id']

# ==================== VALIDATION ====================
# Simple validation function to check configuration

def validate_config():
    """Validate that all required credentials are configured"""
    errors = []

    if DATABASE['password'] == 'your_password':
        errors.append("✗ DATABASE password not configured")

    if DHAN['client_code'] == '1101185795':
        errors.append("✗ DHAN client_code not configured")

    if DHAN['token_id'] == 'your_token_id':
        errors.append("✗ DHAN token_id not configured")

    if errors:
        print("Configuration Errors:")
        for error in errors:
            print(f"  {error}")
        return False
    else:
        print("✓ Configuration validation passed!")
        return True

# Run validation
if __name__ == "__main__":
    validate_config()

