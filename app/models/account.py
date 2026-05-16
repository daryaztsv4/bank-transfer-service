from sqlalchemy.orm import relationship

from app.extensions import db


class Account(db.Model):
    __tablename__ = "accounts"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, unique=True)
    account_number = db.Column(db.String(20), nullable=False, unique=True, index=True)
    balance = db.Column(db.Numeric(12, 2), nullable=False, default=0)
    created_at = db.Column(db.DateTime, nullable=False, server_default=db.func.now())

    user = relationship("User", back_populates="account")
    sent_transfers = relationship(
        "Transfer",
        foreign_keys="Transfer.sender_account_id",
        back_populates="sender_account",
        lazy="dynamic",
    )
    received_transfers = relationship(
        "Transfer",
        foreign_keys="Transfer.recipient_account_id",
        back_populates="recipient_account",
        lazy="dynamic",
    )
