"""
Security helpers: password/PIN hashing, verification, and masking.

PINs and passwords are never stored or compared in plain text. We use
Python's built-in `hashlib` with a random per-credential salt (via
`secrets`) and PBKDF2-HMAC, which needs no third-party dependency and
is strong enough for a simulation of this kind.
"""

import hashlib
import hmac
import secrets

_ITERATIONS = 100_000
_ALGO = "sha256"


def hash_secret(secret: str) -> str:
    """Hash a PIN or password, returning 'salt$hash' (both hex)."""
    salt = secrets.token_hex(16)
    digest = hashlib.pbkdf2_hmac(_ALGO, secret.encode(), bytes.fromhex(salt), _ITERATIONS)
    return f"{salt}${digest.hex()}"


def verify_secret(secret: str, stored: str) -> bool:
    """Check a PIN/password against a stored 'salt$hash' value."""
    try:
        salt, digest_hex = stored.split("$")
    except ValueError:
        return False
    new_digest = hashlib.pbkdf2_hmac(_ALGO, secret.encode(), bytes.fromhex(salt), _ITERATIONS)
    return hmac.compare_digest(new_digest.hex(), digest_hex)


def mask_account_number(account_number: str) -> str:
    """Show only the last 4 digits of an account number, e.g. ******1234."""
    if len(account_number) <= 4:
        return "*" * len(account_number)
    return "*" * (len(account_number) - 4) + account_number[-4:]


def masked_input(prompt: str) -> str:
    """
    Read a PIN/password from the console without echoing it.
    Falls back to visible input if the terminal doesn't support getpass
    (e.g. some IDE consoles), so the app never crashes on input.
    """
    import getpass
    try:
        return getpass.getpass(prompt)
    except Exception:
        return input(prompt)
