"""
Authentication service: handles customer login (account number + PIN),
failed-attempt tracking, account locking, PIN changes, and admin login.
"""

import config
from models.user import User
from utils.security import hash_secret, verify_secret


class AuthenticationError(Exception):
    pass


class AccountLockedError(AuthenticationError):
    pass


class AuthenticationService:
    def __init__(self, db):
        self.db = db

    # -- customer login -------------------------------------------------
    def get_user(self, account_number: str) -> User:
        row = self.db.fetchone("SELECT * FROM users WHERE account_number = ?", (account_number,))
        return User.from_row(row)

    def login(self, account_number: str, pin: str) -> User:
        user = self.get_user(account_number)
        if user is None:
            raise AuthenticationError("Account not found.")

        if user.status == "DISABLED":
            raise AuthenticationError("This account has been disabled. Contact the bank.")
        if user.status == "LOCKED":
            raise AccountLockedError("Account is locked due to repeated failed attempts.")

        if not verify_secret(pin, user.pin_hash):
            self._register_failed_attempt(user)
            remaining = config.MAX_PIN_ATTEMPTS - (user.failed_attempts + 1)
            if remaining <= 0:
                raise AccountLockedError("Incorrect PIN. Account is now locked.")
            raise AuthenticationError(f"Incorrect PIN. {remaining} attempt(s) remaining.")

        # successful login resets the failed-attempt counter
        self.db.execute(
            "UPDATE users SET failed_attempts = 0 WHERE account_number = ?",
            (account_number,),
        )
        return self.get_user(account_number)

    def _register_failed_attempt(self, user: User):
        new_count = user.failed_attempts + 1
        if new_count >= config.MAX_PIN_ATTEMPTS:
            self.db.execute(
                "UPDATE users SET failed_attempts = ?, status = 'LOCKED' WHERE account_number = ?",
                (new_count, user.account_number),
            )
        else:
            self.db.execute(
                "UPDATE users SET failed_attempts = ? WHERE account_number = ?",
                (new_count, user.account_number),
            )

    def change_pin(self, account_number: str, old_pin: str, new_pin: str, confirm_pin: str):
        user = self.get_user(account_number)
        if user is None:
            raise AuthenticationError("Account not found.")
        if not verify_secret(old_pin, user.pin_hash):
            raise AuthenticationError("Current PIN is incorrect.")
        if new_pin != confirm_pin:
            raise AuthenticationError("New PIN and confirmation do not match.")
        if new_pin == old_pin:
            raise AuthenticationError("New PIN must be different from the current PIN.")

        new_hash = hash_secret(new_pin)
        self.db.execute(
            "UPDATE users SET pin_hash = ? WHERE account_number = ?",
            (new_hash, account_number),
        )
        self.db.execute(
            "INSERT INTO transactions (account_number, type, amount, description) VALUES (?, 'PIN_CHANGE', 0, 'PIN changed successfully')",
            (account_number,),
        )

    def unlock_account(self, account_number: str):
        self.db.execute(
            "UPDATE users SET status = 'ACTIVE', failed_attempts = 0 WHERE account_number = ?",
            (account_number,),
        )

    # -- admin login ------------------------------------------------------
    def admin_login(self, username: str, password: str) -> bool:
        row = self.db.fetchone("SELECT * FROM admin WHERE username = ?", (username,))
        if row is None:
            raise AuthenticationError("Admin username not found.")
        if not verify_secret(password, row["password_hash"]):
            raise AuthenticationError("Incorrect admin password.")
        return True
