import re
from decimal import Decimal, InvalidOperation


ACCOUNT_PATTERN = re.compile(r"^\d{19}$")


def validate_account_number(account_number: str) -> bool:
    return bool(ACCOUNT_PATTERN.match((account_number or "").strip()))


def validate_amount(amount) -> bool:
    try:
        value = Decimal(str(amount))
    except (InvalidOperation, TypeError, ValueError):
        return False
    return value > 0
