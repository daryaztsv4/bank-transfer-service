def mask_account_number(account_number: str) -> str:
    if not account_number or len(account_number) < 4:
        return account_number
    return f"{'*' * (len(account_number) - 4)}{account_number[-4:]}"
