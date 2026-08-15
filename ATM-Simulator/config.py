"""
Central configuration for the ATM Simulator.
Keeping these values in one place makes the app easy to tune
without hunting through the codebase.
"""

import os

# --- Paths -------------------------------------------------------------
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATABASE_DIR = os.path.join(BASE_DIR, "database")
DATABASE_PATH = os.path.join(DATABASE_DIR, "atm.db")
SCHEMA_PATH = os.path.join(DATABASE_DIR, "schema.sql")

# --- Security ------------------------------------------------------------
MAX_PIN_ATTEMPTS = 3          # failed PIN attempts before an account locks
PIN_LENGTH = 4                # required PIN length
ACCOUNT_NUMBER_LENGTH = 10    # generated account number length

# --- Banking rules -------------------------------------------------------
MIN_WITHDRAWAL_AMOUNT = 100
MIN_DEPOSIT_AMOUNT = 1
MAX_WITHDRAWAL_PER_TRANSACTION = 50000
WITHDRAWAL_MULTIPLE = 100      # withdrawals must be a multiple of this (ATM notes)

# --- ATM cash management --------------------------------------------------
# Denominations the ATM stocks and the starting quantity of each note.
DEFAULT_DENOMINATIONS = {
    2000: 20,
    500: 100,
    200: 100,
    100: 100,
}

# --- Transaction history ---------------------------------------------------
MINI_STATEMENT_COUNT = 10  # most recent transactions shown in a mini statement

# --- Default admin account (created automatically on first run) -----------
DEFAULT_ADMIN_USERNAME = "admin"
DEFAULT_ADMIN_PASSWORD = "admin123"  # change this after first login!
