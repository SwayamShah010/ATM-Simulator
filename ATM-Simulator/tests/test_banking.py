"""Unit tests for the banking service: withdrawals and deposits."""

import os
import sys
import unittest
import tempfile

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from database.database import Database
from services.banking import BankingService, BankingError
from utils.security import hash_secret


class TestBanking(unittest.TestCase):
    def setUp(self):
        self.tmp_db = tempfile.NamedTemporaryFile(suffix=".db", delete=False)
        self.tmp_db.close()
        self.db = Database(self.tmp_db.name)
        self.banking = BankingService(self.db)
        self.db.execute(
            "INSERT INTO users (account_number, name, pin_hash, balance) VALUES (?, ?, ?, ?)",
            ("1234567890", "Test User", hash_secret("1111"), 5000.0),
        )

    def tearDown(self):
        self.db.close()
        os.unlink(self.tmp_db.name)

    def test_valid_withdrawal_reduces_balance(self):
        self.banking.withdraw("1234567890", 500)
        self.assertEqual(self.banking.get_balance("1234567890"), 4500.0)

    def test_withdrawal_insufficient_balance(self):
        with self.assertRaises(BankingError):
            self.banking.withdraw("1234567890", 999999)

    def test_withdrawal_insufficient_atm_cash(self):
        # drain the ATM
        self.db.execute("UPDATE atm_cash SET quantity = 0")
        with self.assertRaises(BankingError):
            self.banking.withdraw("1234567890", 500)

    def test_withdrawal_negative_amount_rejected_by_model(self):
        from models.account import Account, InvalidAmountError
        acc = Account("1234567890", "Test User", 5000.0)
        with self.assertRaises(InvalidAmountError):
            acc.apply_withdrawal(-100)

    def test_valid_deposit_increases_balance(self):
        self.banking.deposit("1234567890", 250)
        self.assertEqual(self.banking.get_balance("1234567890"), 5250.0)

    def test_deposit_negative_amount_rejected_by_model(self):
        from models.account import Account, InvalidAmountError
        acc = Account("1234567890", "Test User", 5000.0)
        with self.assertRaises(InvalidAmountError):
            acc.apply_deposit(0)

    def test_deposit_invalid_account(self):
        with self.assertRaises(BankingError):
            self.banking.deposit("0000000000", 100)


if __name__ == "__main__":
    unittest.main()
