"""Small shared utility functions used across the application."""

import random
import string

import config


def generate_account_number() -> str:
    """Generate a random numeric account number of the configured length."""
    first_digit = random.choice("123456789")  # avoid a leading zero
    rest = "".join(random.choices(string.digits, k=config.ACCOUNT_NUMBER_LENGTH - 1))
    return first_digit + rest


def format_currency(amount: float) -> str:
    return f"Rs. {amount:,.2f}"


def calculate_denomination_breakdown(amount: int, cash_inventory: dict) -> dict:
    """
    Work out which notes to dispense for a withdrawal, largest first,
    without exceeding what the ATM actually has in stock.

    Returns a {denomination: count} dict, or {} if the amount cannot be
    made up from the available notes.
    """
    remaining = amount
    breakdown = {}
    for denom in sorted(cash_inventory.keys(), reverse=True):
        available = cash_inventory.get(denom, 0)
        if available <= 0 or denom > remaining:
            continue
        notes_needed = remaining // denom
        notes_used = min(notes_needed, available)
        if notes_used > 0:
            breakdown[denom] = notes_used
            remaining -= notes_used * denom
    if remaining != 0:
        return {}
    return breakdown


def print_divider(char: str = "-", length: int = 46):
    print(char * length)
