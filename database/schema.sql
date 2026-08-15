-- ATM Simulator database schema (SQLite)

CREATE TABLE IF NOT EXISTS users (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    account_number  TEXT UNIQUE NOT NULL,
    name            TEXT NOT NULL,
    pin_hash        TEXT NOT NULL,
    balance         REAL NOT NULL DEFAULT 0,
    account_type    TEXT NOT NULL DEFAULT 'SAVINGS',
    status          TEXT NOT NULL DEFAULT 'ACTIVE',   -- ACTIVE | LOCKED | DISABLED
    failed_attempts INTEGER NOT NULL DEFAULT 0,
    created_at      DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS transactions (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    account_number  TEXT NOT NULL,
    type            TEXT NOT NULL,      -- DEPOSIT | WITHDRAWAL | TRANSFER | TRANSFER_RECEIVED | PIN_CHANGE
    amount          REAL NOT NULL DEFAULT 0,
    description     TEXT,
    timestamp       DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (account_number) REFERENCES users (account_number)
);

CREATE TABLE IF NOT EXISTS atm_cash (
    denomination    INTEGER PRIMARY KEY,
    quantity        INTEGER NOT NULL DEFAULT 0
);

CREATE TABLE IF NOT EXISTS admin (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    username        TEXT UNIQUE NOT NULL,
    password_hash   TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_transactions_account
    ON transactions (account_number);
