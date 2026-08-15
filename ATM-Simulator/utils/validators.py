"""
Reusable input validators. Every function returns (is_valid, message)
so callers can show a clear error without duplicating validation logic.
"""

import config


def validate_pin_format(pin: str):
    if not pin.isdigit():
        return False, "PIN must contain digits only."
    if len(pin) != config.PIN_LENGTH:
        return False, f"PIN must be exactly {config.PIN_LENGTH} digits."
    return True, ""


def validate_account_number_format(account_number: str):
    if not account_number.isdigit():
        return False, "Account number must contain digits only."
    if len(account_number) != config.ACCOUNT_NUMBER_LENGTH:
        return False, f"Account number must be {config.ACCOUNT_NUMBER_LENGTH} digits."
    return True, ""


def validate_amount(amount_str: str, minimum: float = 0.01):
    try:
        amount = float(amount_str)
    except (TypeError, ValueError):
        return False, "Amount must be a number.", None
    if amount <= 0:
        return False, "Amount must be greater than zero.", None
    if amount < minimum:
        return False, f"Amount must be at least {minimum}.", None
    return True, "", round(amount, 2)


def validate_withdrawal_amount(amount_str: str):
    is_valid, message, amount = validate_amount(amount_str, config.MIN_WITHDRAWAL_AMOUNT)
    if not is_valid:
        return is_valid, message, amount
    if amount > config.MAX_WITHDRAWAL_PER_TRANSACTION:
        return False, f"Cannot withdraw more than {config.MAX_WITHDRAWAL_PER_TRANSACTION} per transaction.", None
    if amount % config.WITHDRAWAL_MULTIPLE != 0:
        return False, f"Withdrawal amount must be a multiple of {config.WITHDRAWAL_MULTIPLE}.", None
    return True, "", amount


def validate_deposit_amount(amount_str: str):
    return validate_amount(amount_str, config.MIN_DEPOSIT_AMOUNT)


def validate_name(name: str):
    if not name or not name.strip():
        return False, "Name cannot be empty."
    if not all(part.isalpha() for part in name.split()):
        return False, "Name must contain only letters and spaces."
    return True, ""
