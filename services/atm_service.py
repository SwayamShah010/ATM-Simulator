"""ATM service: exposes cash-management operations to the UI/admin layer."""

from models.atm import ATM


class ATMService:
    def __init__(self, db):
        self.db = db
        self.atm = ATM(db)

    def get_inventory(self) -> dict:
        return self.atm.get_cash_inventory()

    def total_cash(self) -> int:
        return self.atm.total_cash()

    def load_cash(self, denomination: int, quantity: int):
        self.atm.load_cash(denomination, quantity)

    def dispense(self, amount: int) -> dict:
        return self.atm.dispense(amount)

    def deposit_cash(self, amount: int):
        self.atm.deposit_cash(amount)
