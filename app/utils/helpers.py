from decimal import Decimal


def generate_account_number(user_id: int) -> str:
    return f"40817{user_id:014d}"


def to_decimal(value) -> Decimal:
    return Decimal(str(value)).quantize(Decimal("0.01"))
