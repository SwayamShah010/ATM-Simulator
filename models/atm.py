"""
ATM model: tracks the machine's own cash inventory (denominations and
quantities) independently of any customer account.
"""


class InsufficientCashError(Exception):
    pass


class ATM:
    def __init__(self, db):
        self.db = db

    def get_cash_inventory(self) -> dict:
        rows = self.db.fetchall("SELECT denomination, quantity FROM atm_cash ORDER BY denomination DESC")
        return {row["denomination"]: row["quantity"] for row in rows}

    def total_cash(self) -> int:
        return sum(denom * qty for denom, qty in self.get_cash_inventory().items())

    def can_dispense(self, amount: int) -> bool:
        from utils.helpers import calculate_denomination_breakdown
        breakdown = calculate_denomination_breakdown(amount, self.get_cash_inventory())
        return bool(breakdown) or amount == 0

    def dispense(self, amount: int) -> dict:
        """Deduct notes for a withdrawal. Raises InsufficientCashError if not possible."""
        from utils.helpers import calculate_denomination_breakdown
        breakdown = calculate_denomination_breakdown(amount, self.get_cash_inventory())
        if not breakdown:
            raise InsufficientCashError("ATM cannot dispense this amount with available denominations.")
        for denom, count in breakdown.items():
            self.db.execute(
                "UPDATE atm_cash SET quantity = quantity - ? WHERE denomination = ?",
                (count, denom),
            )
        return breakdown

    def load_cash(self, denomination: int, quantity: int):
        existing = self.db.fetchone("SELECT quantity FROM atm_cash WHERE denomination = ?", (denomination,))
        if existing:
            self.db.execute(
                "UPDATE atm_cash SET quantity = quantity + ? WHERE denomination = ?",
                (quantity, denomination),
            )
        else:
            self.db.execute(
                "INSERT INTO atm_cash (denomination, quantity) VALUES (?, ?)",
                (denomination, quantity),
            )

    def deposit_cash(self, amount: int):
        """
        Credit deposited cash back into ATM inventory using the largest
        available denomination first (simplified — real ATMs sort notes).
        """
        inventory = self.get_cash_inventory()
        if not inventory:
            return
        largest = max(inventory.keys())
        self.db.execute(
            "UPDATE atm_cash SET quantity = quantity + ? WHERE denomination = ?",
            (amount // largest, largest),
        )
        remainder = amount % largest
        if remainder and inventory:
            smallest = min(inventory.keys())
            self.db.execute(
                "UPDATE atm_cash SET quantity = quantity + ? WHERE denomination = ?",
                (remainder // smallest if smallest else 0, smallest),
            )
