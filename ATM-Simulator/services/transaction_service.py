"""Transaction service: records and retrieves transaction history."""

import config
from models.transaction import Transaction


class TransactionService:
    def __init__(self, db):
        self.db = db

    def record(self, account_number: str, tx_type: str, amount: float, description: str = ""):
        self.db.execute(
            "INSERT INTO transactions (account_number, type, amount, description) VALUES (?, ?, ?, ?)",
            (account_number, tx_type, amount, description),
        )

    def get_history(self, account_number: str, limit: int = None):
        query = "SELECT * FROM transactions WHERE account_number = ? ORDER BY timestamp DESC"
        params = (account_number,)
        if limit:
            query += " LIMIT ?"
            params = (account_number, limit)
        rows = self.db.fetchall(query, params)
        return [Transaction.from_row(r) for r in rows]

    def get_mini_statement(self, account_number: str):
        return self.get_history(account_number, limit=config.MINI_STATEMENT_COUNT)

    def get_all_transactions(self, limit: int = 200):
        rows = self.db.fetchall(
            "SELECT * FROM transactions ORDER BY timestamp DESC LIMIT ?", (limit,)
        )
        return [Transaction.from_row(r) for r in rows]
