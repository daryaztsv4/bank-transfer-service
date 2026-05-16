from dataclasses import dataclass

from werkzeug.security import check_password_hash, generate_password_hash

from app.extensions import db
from app.models.account import Account
from app.models.audit_log import AuditLog
from app.models.user import User
from app.repositories.user_repository import UserRepository
from app.utils.helpers import generate_account_number


@dataclass
class ServiceResult:
    success: bool
    message: str
    user: User | None = None


class AuthService:
    @staticmethod
    def register_user(full_name: str, email: str, password: str) -> ServiceResult:
        normalized_email = email.lower().strip()
        if UserRepository.get_by_email(normalized_email):
            return ServiceResult(False, "Пользователь с таким email уже существует.")

        user = User(
            full_name=full_name.strip(),
            email=normalized_email,
            password_hash=generate_password_hash(password),
            role="user",
        )
        db.session.add(user)
        db.session.flush()

        account = Account(
            user_id=user.id,
            account_number=generate_account_number(user.id),
            balance=100000.00,
        )
        db.session.add(account)
        db.session.add(
            AuditLog(
                user_id=user.id,
                action="register",
                details=f"Регистрация нового пользователя {user.email}",
            )
        )
        db.session.commit()
        return ServiceResult(True, "Регистрация прошла успешно. Теперь можно войти.", user=user)

    @staticmethod
    def authenticate(email: str, password: str) -> ServiceResult:
        user = UserRepository.get_by_email(email)
        if not user or not check_password_hash(user.password_hash, password):
            return ServiceResult(False, "Неверный email или пароль.")

        db.session.add(
            AuditLog(
                user_id=user.id,
                action="login",
                details=f"Пользователь {user.email} выполнил вход",
            )
        )
        db.session.commit()
        return ServiceResult(True, "Вход выполнен успешно.", user=user)

    @staticmethod
    def logout(user: User) -> None:
        db.session.add(
            AuditLog(
                user_id=user.id,
                action="logout",
                details=f"Пользователь {user.email} вышел из системы",
            )
        )
        db.session.commit()
