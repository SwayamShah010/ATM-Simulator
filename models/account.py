"""
Account model. Wraps the balance-affecting logic (deposit/withdraw)
independently of persistence, so it's easy to unit test in isolation.
"""

from dataclasses import dataclass


class InsufficientBalanceError(Exception):
    pass


class InvalidAmountError(Exception):
    pass


@dataclass
class Account:
    account_number: str
    name: str
    balance: float
    account_type: str = "SAVINGS"
    status: str = "ACTIVE"

    @classmethod
    def from_row(cls, row):
        if row is None:
            return None
        return cls(
            account_number=row["account_number"],
            name=row["name"],
            balance=row["balance"],
            account_type=row["account_type"],
            status=row["status"],
        )

    def can_withdraw(self, amount: float) -> bool:
        return amount > 0 and amount <= self.balance

    def apply_withdrawal(self, amount: float):
        if amount <= 0:
            raise InvalidAmountError("Withdrawal amount must be positive.")
        if amount > self.balance:
            raise InsufficientBalanceError("Insufficient account balance.")
        self.balance = round(self.balance - amount, 2)

    def apply_deposit(self, amount: float):
        if amount <= 0:
            raise InvalidAmountError("Deposit amount must be positive.")
        self.balance = round(self.balance + amount, 2)
