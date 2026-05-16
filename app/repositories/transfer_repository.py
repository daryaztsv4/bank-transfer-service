from sqlalchemy import or_

from app.models.transfer import Transfer


class TransferRepository:
    @staticmethod
    def get_user_history(account_id: int):
        return (
            Transfer.query.filter(
                or_(
                    Transfer.sender_account_id == account_id,
                    Transfer.recipient_account_id == account_id,
                )
            )
            .order_by(Transfer.created_at.desc())
            .all()
        )

    @staticmethod
    def get_all():
        return Transfer.query.order_by(Transfer.created_at.desc()).all()
