# ATM Simulator — Python

A console-based ATM simulation built in Python with SQLite persistence,
object-oriented design, and a layered architecture (models / services / UI).
It implements everything from the PRD: authentication with PIN hashing and
account lockout, balance/withdraw/deposit/transfer, transaction history,
PIN changes, an admin panel for account and cash management, and a
denomination-aware ATM cash inventory.

## Features

**Customer**
- Secure login with account number + PIN (masked input, hashed PINs)
- Account lockout after repeated failed attempts
- Check balance, withdraw, deposit, transfer funds
- Mini statement (last 10) and full transaction history
- Change PIN, view masked account details

**Admin**
- Create, view, search, enable/disable, unlock, and delete accounts
- View all transactions across the bank
- Manage the ATM's cash inventory (view stock, load new notes)

**Security**
- PINs and the admin password are hashed with PBKDF2-HMAC-SHA256 + per-credential salt (never stored in plain text)
- Account numbers and PINs are masked wherever displayed or entered
- Parameterized SQL everywhere (no string-built queries)
- Configurable max PIN attempts before lockout

## Project Structure

```
ATM-Simulator/
├── main.py                  # entry point
├── config.py                 # all tunable settings in one place
├── database/
│   ├── database.py           # SQLite connection + schema bootstrap
│   ├── schema.sql
│   └── atm.db                 # created automatically on first run
├── models/                    # OOP domain models (User, Account, Transaction, ATM)
├── services/                  # business logic (auth, banking, transactions, ATM cash)
├── ui/                        # console menus (main, customer, admin)
├── utils/                     # validators, security, helpers
├── tests/                     # unit tests (pytest / unittest)
├── requirements.txt
└── .gitignore
```

## Getting Started

Requires Python 3.11+. No third-party packages are needed to run the app.

```bash
cd ATM-Simulator
python main.py
```

On first run, the app automatically creates `database/atm.db`, seeds the
ATM's starting cash inventory, and creates a default admin account:

```
username: admin
password: admin123
```

**Change this password's underlying account or PIN scheme before using this
for anything beyond a learning project** — see Future Enhancements below.

### Creating your first customer account

1. From the welcome screen, choose **2. Admin Login** and sign in.
2. Choose **1. Create Account**, enter a name and a 4-digit PIN.
3. The app generates a 10-digit account number — share it with the "customer".
4. Log out of admin, choose **1. Customer Login**, and sign in with that
   account number + PIN.

## Running Tests

```bash
pip install -r requirements.txt
pytest tests/ -v
```

21 unit tests cover authentication (login, lockout, PIN change), banking
(withdrawals, deposits, insufficient funds/cash), and transfers/transaction
history.

## Database Schema

- **users** — account number, name, hashed PIN, balance, type, status, failed-attempt counter
- **transactions** — every deposit, withdrawal, transfer, and PIN change, tied to an account
- **atm_cash** — denomination → quantity, so withdrawals dispense real notes
- **admin** — admin username + hashed password

## Design Notes

- **Denomination-aware withdrawals**: the ATM calculates the largest-notes-first
  breakdown for a withdrawal and only allows it if the inventory can make exact change.
- **Transfers** are atomic at the application level: the sender's debit and
  recipient's credit are both applied (and both logged as separate transaction
  records — `TRANSFER` and `TRANSFER_RECEIVED`) before returning to the caller.
- **Account/PIN lockout**: after `MAX_PIN_ATTEMPTS` (default 3) consecutive
  failed logins, the account status flips to `LOCKED`; an admin must unlock it.

## Future Enhancements

- ATM card number + expiry simulation
- OTP / two-factor authentication
- UPI / QR payment simulation
- Digital receipts and PDF bank statements
- Transaction analytics dashboard
- Multi-language support (English, Hindi, Marathi)
- CustomTkinter GUI on top of the existing service layer (the `services/`
  layer is UI-agnostic by design, so a GUI can call the same
  `BankingService` / `AuthenticationService` classes used by the console UI)
