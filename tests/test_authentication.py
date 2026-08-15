"""Unit tests for the authentication service."""

import os
import sys
import unittest
import tempfile

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import config
from database.database import Database
from services.authentication import (
    AuthenticationService,
    AuthenticationError,
    AccountLockedError,
)
from utils.security import hash_secret


class TestAuthentication(unittest.TestCase):
    def setUp(self):
        self.tmp_db = tempfile.NamedTemporaryFile(suffix=".db", delete=False)
        self.tmp_db.close()
        self.db = Database(self.tmp_db.name)
        self.auth = AuthenticationService(self.db)
        self.db.execute(
            "INSERT INTO users (account_number, name, pin_hash, balance) VALUES (?, ?, ?, ?)",
            ("1234567890", "Test User", hash_secret("1111"), 1000.0),
        )

    def tearDown(self):
        self.db.close()
        os.unlink(self.tmp_db.name)

    def test_correct_credentials_login(self):
        user = self.auth.login("1234567890", "1111")
        self.assertEqual(user.name, "Test User")

    def test_incorrect_pin_raises(self):
        with self.assertRaises(AuthenticationError):
            self.auth.login("1234567890", "0000")

    def test_invalid_account_raises(self):
        with self.assertRaises(AuthenticationError):
            self.auth.login("0000000000", "1111")

    def test_account_locks_after_max_attempts(self):
        for _ in range(config.MAX_PIN_ATTEMPTS - 1):
            with self.assertRaises(AuthenticationError):
                self.auth.login("1234567890", "0000")
        with self.assertRaises(AccountLockedError):
            self.auth.login("1234567890", "0000")

        # further attempts, even with the correct PIN, should fail while locked
        with self.assertRaises(AccountLockedError):
            self.auth.login("1234567890", "1111")

    def test_unlock_account_restores_access(self):
        for _ in range(config.MAX_PIN_ATTEMPTS):
            try:
                self.auth.login("1234567890", "0000")
            except AuthenticationError:
                pass
        self.auth.unlock_account("1234567890")
        user = self.auth.login("1234567890", "1111")
        self.assertEqual(user.status, "ACTIVE")

    def test_change_pin_success(self):
        self.auth.change_pin("1234567890", "1111", "2222", "2222")
        user = self.auth.login("1234567890", "2222")
        self.assertIsNotNone(user)

    def test_change_pin_wrong_old_pin(self):
        with self.assertRaises(AuthenticationError):
            self.auth.change_pin("1234567890", "9999", "2222", "2222")

    def test_change_pin_mismatched_confirmation(self):
        with self.assertRaises(AuthenticationError):
            self.auth.change_pin("1234567890", "1111", "2222", "3333")


if __name__ == "__main__":
    unittest.main()
