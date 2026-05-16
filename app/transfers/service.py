from dataclasses import dataclass
from decimal import Decimal

from sqlalchemy.exc import SQLAlchemyError

from app.extensions import db
from app.models.account import Account
from app.models.audit_log import AuditLog
from app.models.transfer import Transfer
from app.repositories.transfer_repository import TransferRepository
from app.utils.helpers import to_decimal
from app.utils.validators import validate_account_number, validate_amount


@dataclass
class TransferValidationResult:
    success: bool
    message: str
    recipient_account: Account | None = None
    amount: Decimal | None = None


@dataclass
class TransferExecutionResult:
    success: bool
    message: str
    transfer: Transfer | None = None


class TransferService:
    @staticmethod
    def validate_transfer_request(sender_account: Account, recipient_account_number: str, amount, comment: str = ""):
        normalized_number = (recipient_account_number or "").strip()

        if not validate_account_number(normalized_number):
            return TransferValidationResult(False, "Номер счёта должен содержать 19 цифр.")

        if not validate_amount(amount):
            return TransferValidationResult(False, "Сумма перевода должна быть больше 0.")

        decimal_amount = to_decimal(amount)
        recipient_account = Account.query.filter_by(account_number=normalized_number).first()

        if not recipient_account:
            return TransferValidationResult(False, "Счёт получателя не найден.")

        if recipient_account.id == sender_account.id:
            return TransferValidationResult(False, "Нельзя переводить средства на собственный счёт.")

        if to_decimal(sender_account.balance) < decimal_amount:
            return TransferValidationResult(False, "Недостаточно средств для выполнения перевода.")

        return TransferValidationResult(
            True,
            "Данные перевода проверены. Можно подтверждать операцию.",
            recipient_account=recipient_account,
            amount=decimal_amount,
        )

    @staticmethod
    def execute_transfer(sender_account: Account, recipient_account: Account, amount, comment: str = ""):
        decimal_amount = to_decimal(amount)

        try:
            if to_decimal(sender_account.balance) < decimal_amount:
                return TransferExecutionResult(False, "Недостаточно средств на счёте отправителя.")

            sender_account.balance = to_decimal(sender_account.balance) - decimal_amount
            recipient_account.balance = to_decimal(recipient_account.balance) + decimal_amount

            transfer = Transfer(
                sender_account_id=sender_account.id,
                recipient_account_id=recipient_account.id,
                amount=decimal_amount,
                comment=(comment or "").strip() or None,
                status="completed",
            )
            db.session.add(transfer)
            db.session.add(
                AuditLog(
                    user_id=sender_account.user_id,
                    action="transfer_created",
                    details=(
                        f"Перевод {decimal_amount} со счёта {sender_account.account_number} "
                        f"на счёт {recipient_account.account_number}"
                    ),
                )
            )
            db.session.commit()
            return TransferExecutionResult(True, "Перевод выполнен успешно.", transfer=transfer)
        except SQLAlchemyError:
            db.session.rollback()
            return TransferExecutionResult(False, "Во время выполнения перевода произошла ошибка базы данных.")

    @staticmethod
    def get_history_for_account(account_id: int):
        return TransferRepository.get_user_history(account_id)
