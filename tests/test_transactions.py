"""Unit tests for transfers and transaction history recording."""

import os
import sys
import unittest
import tempfile

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from database.database import Database
from services.banking import BankingService, BankingError
from utils.security import hash_secret


class TestTransactions(unittest.TestCase):
    def setUp(self):
        self.tmp_db = tempfile.NamedTemporaryFile(suffix=".db", delete=False)
        self.tmp_db.close()
        self.db = Database(self.tmp_db.name)
        self.banking = BankingService(self.db)
        self.db.execute(
            "INSERT INTO users (account_number, name, pin_hash, balance) VALUES (?, ?, ?, ?)",
            ("1111111111", "Sender", hash_secret("1111"), 3000.0),
        )
        self.db.execute(
            "INSERT INTO users (account_number, name, pin_hash, balance) VALUES (?, ?, ?, ?)",
            ("2222222222", "Recipient", hash_secret("2222"), 1000.0),
        )

    def tearDown(self):
        self.db.close()
        os.unlink(self.tmp_db.name)

    def test_valid_transfer_updates_both_balances(self):
        self.banking.transfer("1111111111", "2222222222", 500)
        self.assertEqual(self.banking.get_balance("1111111111"), 2500.0)
        self.assertEqual(self.banking.get_balance("2222222222"), 1500.0)

    def test_transfer_to_nonexistent_recipient(self):
        with self.assertRaises(BankingError):
            self.banking.transfer("1111111111", "9999999999", 100)

    def test_transfer_insufficient_balance(self):
        with self.assertRaises(BankingError):
            self.banking.transfer("1111111111", "2222222222", 999999)

    def test_transfer_to_own_account_rejected(self):
        with self.assertRaises(BankingError):
            self.banking.transfer("1111111111", "1111111111", 100)

    def test_transaction_history_recorded(self):
        self.banking.deposit("1111111111", 200)
        self.banking.withdraw("1111111111", 100)
        history = self.banking.transactions.get_history("1111111111")
        types = [tx.type for tx in history]
        self.assertIn("DEPOSIT", types)
        self.assertIn("WITHDRAWAL", types)

    def test_mini_statement_limits_results(self):
        for _ in range(15):
            self.banking.deposit("1111111111", 10)
        mini = self.banking.transactions.get_mini_statement("1111111111")
        self.assertLessEqual(len(mini), 10)


if __name__ == "__main__":
    unittest.main()
