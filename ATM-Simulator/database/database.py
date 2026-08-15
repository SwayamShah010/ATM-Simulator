"""
Database access layer. Wraps sqlite3 so the rest of the app never has
to deal with raw connections or SQL strings directly.
"""

import os
import sqlite3

import config
from utils.security import hash_secret


class Database:
    """Thin wrapper around a SQLite connection with schema bootstrap."""

    def __init__(self, db_path: str = config.DATABASE_PATH):
        self.db_path = db_path
        os.makedirs(os.path.dirname(db_path), exist_ok=True)
        self.conn = sqlite3.connect(self.db_path)
        self.conn.row_factory = sqlite3.Row
        self.conn.execute("PRAGMA foreign_keys = ON")
        self._initialize_schema()
        self._seed_defaults()

    # -- setup -------------------------------------------------------
    def _initialize_schema(self):
        with open(config.SCHEMA_PATH, "r") as f:
            self.conn.executescript(f.read())
        self.conn.commit()

    def _seed_defaults(self):
        cur = self.conn.execute("SELECT COUNT(*) FROM admin")
        if cur.fetchone()[0] == 0:
            self.conn.execute(
                "INSERT INTO admin (username, password_hash) VALUES (?, ?)",
                (config.DEFAULT_ADMIN_USERNAME, hash_secret(config.DEFAULT_ADMIN_PASSWORD)),
            )

        cur = self.conn.execute("SELECT COUNT(*) FROM atm_cash")
        if cur.fetchone()[0] == 0:
            for denom, qty in config.DEFAULT_DENOMINATIONS.items():
                self.conn.execute(
                    "INSERT INTO atm_cash (denomination, quantity) VALUES (?, ?)",
                    (denom, qty),
                )
        self.conn.commit()

    # -- generic helpers ----------------------------------------------
    def execute(self, query: str, params: tuple = ()):
        cur = self.conn.execute(query, params)
        self.conn.commit()
        return cur

    def fetchone(self, query: str, params: tuple = ()):
        cur = self.conn.execute(query, params)
        return cur.fetchone()

    def fetchall(self, query: str, params: tuple = ()):
        cur = self.conn.execute(query, params)
        return cur.fetchall()

    def close(self):
        self.conn.close()
