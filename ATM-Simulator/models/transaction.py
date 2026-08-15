"""Transaction model: an immutable record of a single account event."""

from dataclasses import dataclass


class TransactionType:
    DEPOSIT = "DEPOSIT"
    WITHDRAWAL = "WITHDRAWAL"
    TRANSFER = "TRANSFER"
    TRANSFER_RECEIVED = "TRANSFER_RECEIVED"
    PIN_CHANGE = "PIN_CHANGE"


@dataclass
class Transaction:
    id: int
    account_number: str
    type: str
    amount: float
    description: str
    timestamp: str

    @classmethod
    def from_row(cls, row):
        if row is None:
            return None
        return cls(
            id=row["id"],
            account_number=row["account_number"],
            type=row["type"],
            amount=row["amount"],
            description=row["description"],
            timestamp=row["timestamp"],
        )

    def __str__(self):
        sign = "+" if self.type in (TransactionType.DEPOSIT, TransactionType.TRANSFER_RECEIVED) else "-"
        amount_display = f"{sign}Rs. {self.amount:,.2f}" if self.amount else ""
        return f"[{self.timestamp}] {self.type:<18} {amount_display:<15} {self.description or ''}"
