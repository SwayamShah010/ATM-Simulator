"""User model: represents a bank customer's identity and credentials."""

from dataclasses import dataclass


@dataclass
class User:
    id: int
    account_number: str
    name: str
    pin_hash: str
    account_type: str
    status: str
    failed_attempts: int
    created_at: str

    @classmethod
    def from_row(cls, row):
        if row is None:
            return None
        return cls(
            id=row["id"],
            account_number=row["account_number"],
            name=row["name"],
            pin_hash=row["pin_hash"],
            account_type=row["account_type"],
            status=row["status"],
            failed_attempts=row["failed_attempts"],
            created_at=row["created_at"],
        )

    @property
    def is_active(self) -> bool:
        return self.status == "ACTIVE"

    @property
    def is_locked(self) -> bool:
        return self.status == "LOCKED"
