"""
Banking service: the core business logic for balance, withdrawal,
deposit, transfer, and account-detail operations. This is where
account rules, ATM cash rules, and transaction logging come together.
"""

import config
from models.account import Account, InsufficientBalanceError, InvalidAmountError
from models.atm import InsufficientCashError
from models.transaction import TransactionType
from services.atm_service import ATMService
from services.transaction_service import TransactionService


class BankingError(Exception):
    pass


class BankingService:
    def __init__(self, db):
        self.db = db
        self.transactions = TransactionService(db)
        self.atm_service = ATMService(db)

    # -- helpers -------------------------------------------------------
    def get_account(self, account_number: str) -> Account:
        row = self.db.fetchone("SELECT * FROM users WHERE account_number = ?", (account_number,))
        return Account.from_row(row)

    def get_balance(self, account_number: str) -> float:
        account = self.get_account(account_number)
        if account is None:
            raise BankingError("Account not found.")
        return account.balance

    def _set_balance(self, account_number: str, new_balance: float):
        self.db.execute(
            "UPDATE users SET balance = ? WHERE account_number = ?",
            (new_balance, account_number),
        )

    # -- withdrawal ------------------------------------------------------
    def withdraw(self, account_number: str, amount: float) -> dict:
        account = self.get_account(account_number)
        if account is None:
            raise BankingError("Account not found.")

        try:
            projected = Account(account.account_number, account.name, account.balance)
            projected.apply_withdrawal(amount)
        except (InsufficientBalanceError, InvalidAmountError) as e:
            raise BankingError(str(e))

        if not self.atm_service.atm.can_dispense(int(amount)):
            raise BankingError("ATM cannot dispense this amount right now (insufficient cash/denominations).")

        try:
            breakdown = self.atm_service.dispense(int(amount))
        except InsufficientCashError as e:
            raise BankingError(str(e))

        self._set_balance(account_number, projected.balance)
        self.transactions.record(
            account_number, TransactionType.WITHDRAWAL, amount, "Cash withdrawal"
        )
        return breakdown

    # -- deposit -----------------------------------------------------------
    def deposit(self, account_number: str, amount: float):
        account = self.get_account(account_number)
        if account is None:
            raise BankingError("Account not found.")

        try:
            account.apply_deposit(amount)
        except InvalidAmountError as e:
            raise BankingError(str(e))

        self._set_balance(account_number, account.balance)
        self.atm_service.deposit_cash(int(amount))
        self.transactions.record(
            account_number, TransactionType.DEPOSIT, amount, "Cash deposit"
        )

    # -- transfer -----------------------------------------------------------
    def transfer(self, from_account: str, to_account: str, amount: float):
        if from_account == to_account:
            raise BankingError("Cannot transfer to your own account.")

        sender = self.get_account(from_account)
        if sender is None:
            raise BankingError("Sender account not found.")

        recipient = self.get_account(to_account)
        if recipient is None:
            raise BankingError("Recipient account does not exist.")
        if recipient.status != "ACTIVE":
            raise BankingError("Recipient account is not active.")

        try:
            sender.apply_withdrawal(amount)
        except (InsufficientBalanceError, InvalidAmountError) as e:
            raise BankingError(str(e))

        recipient.apply_deposit(amount)

        self._set_balance(from_account, sender.balance)
        self._set_balance(to_account, recipient.balance)

        self.transactions.record(
            from_account, TransactionType.TRANSFER, amount, f"Transfer to {to_account[-4:].rjust(len(to_account), '*')}"
        )
        self.transactions.record(
            to_account, TransactionType.TRANSFER_RECEIVED, amount, f"Transfer from {from_account[-4:].rjust(len(from_account), '*')}"
        )

    # -- account details ------------------------------------------------
    def get_account_details(self, account_number: str) -> Account:
        account = self.get_account(account_number)
        if account is None:
            raise BankingError("Account not found.")
        return account

    # -- admin: account management ---------------------------------------
    def create_account(self, account_number: str, name: str, pin_hash: str,
                        account_type: str = "SAVINGS", opening_balance: float = 0.0):
        existing = self.get_account(account_number)
        if existing is not None:
            raise BankingError("Account number already exists.")
        self.db.execute(
            "INSERT INTO users (account_number, name, pin_hash, balance, account_type, status) "
            "VALUES (?, ?, ?, ?, ?, 'ACTIVE')",
            (account_number, name, pin_hash, opening_balance, account_type),
        )

    def list_accounts(self):
        rows = self.db.fetchall("SELECT * FROM users ORDER BY created_at DESC")
        return [Account.from_row(r) for r in rows]

    def search_accounts(self, keyword: str):
        like = f"%{keyword}%"
        rows = self.db.fetchall(
            "SELECT * FROM users WHERE account_number LIKE ? OR name LIKE ? ORDER BY created_at DESC",
            (like, like),
        )
        return [Account.from_row(r) for r in rows]

    def set_account_status(self, account_number: str, status: str):
        if status not in ("ACTIVE", "DISABLED", "LOCKED"):
            raise BankingError("Invalid status.")
        account = self.get_account(account_number)
        if account is None:
            raise BankingError("Account not found.")
        self.db.execute(
            "UPDATE users SET status = ?, failed_attempts = 0 WHERE account_number = ?",
            (status, account_number),
        )

    def delete_account(self, account_number: str):
        account = self.get_account(account_number)
        if account is None:
            raise BankingError("Account not found.")
        self.db.execute("DELETE FROM transactions WHERE account_number = ?", (account_number,))
        self.db.execute("DELETE FROM users WHERE account_number = ?", (account_number,))
