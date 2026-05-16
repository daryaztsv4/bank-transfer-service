from app.models.audit_log import AuditLog
from app.repositories.transfer_repository import TransferRepository
from app.repositories.user_repository import UserRepository


class AdminService:
    @staticmethod
    def get_users():
        return UserRepository.get_all()

    @staticmethod
    def get_transfers():
        return TransferRepository.get_all()

    @staticmethod
    def get_audit_logs():
        return AuditLog.query.order_by(AuditLog.created_at.desc()).all()
