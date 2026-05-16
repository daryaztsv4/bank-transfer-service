from sqlalchemy.orm import relationship

from app.extensions import db


class Transfer(db.Model):
    __tablename__ = "transfers"

    id = db.Column(db.Integer, primary_key=True)
    sender_account_id = db.Column(db.Integer, db.ForeignKey("accounts.id"), nullable=False)
    recipient_account_id = db.Column(db.Integer, db.ForeignKey("accounts.id"), nullable=False)
    amount = db.Column(db.Numeric(12, 2), nullable=False)
    comment = db.Column(db.String(255), nullable=True)
    status = db.Column(db.String(20), nullable=False, default="completed")
    created_at = db.Column(db.DateTime, nullable=False, server_default=db.func.now())

    sender_account = relationship("Account", foreign_keys=[sender_account_id], back_populates="sent_transfers")
    recipient_account = relationship("Account", foreign_keys=[recipient_account_id], back_populates="received_transfers")
