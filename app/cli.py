import click
from werkzeug.security import generate_password_hash

from app.extensions import db
from app.models.account import Account
from app.models.audit_log import AuditLog
from app.models.transfer import Transfer
from app.models.user import User
from app.utils.helpers import generate_account_number


def register_commands(app):
    @app.cli.command("init-db")
    def init_db():
        """Создать все таблицы."""
        db.create_all()
        click.echo("База данных инициализирована.")

    @app.cli.command("seed-demo")
    def seed_demo():
        """Заполнить демо-данными."""
        db.create_all()

        if User.query.filter_by(email="admin@example.com").first():
            click.echo("Демо-данные уже существуют. Повторное заполнение не требуется.")
            return

        users = [
            {
                "full_name": "Администратор системы",
                "email": "admin@example.com",
                "password": "Admin123!",
                "role": "admin",
                "balance": 500000.00,
            },
            {
                "full_name": "Иван Петров",
                "email": "ivan@example.com",
                "password": "User123!",
                "role": "user",
                "balance": 120000.00,
            },
            {
                "full_name": "Мария Смирнова",
                "email": "maria@example.com",
                "password": "User123!",
                "role": "user",
                "balance": 90000.00,
            },
        ]

        for item in users:
            user = User(
                full_name=item["full_name"],
                email=item["email"],
                password_hash=generate_password_hash(item["password"]),
                role=item["role"],
            )
            db.session.add(user)
            db.session.flush()

            account = Account(
                user_id=user.id,
                account_number=generate_account_number(user.id),
                balance=item["balance"],
            )
            db.session.add(account)
            db.session.add(
                AuditLog(
                    user_id=user.id,
                    action="seed_user_created",
                    details=f"Создан демонстрационный пользователь {user.email}",
                )
            )

        db.session.commit()
        click.echo("Демо-данные созданы успешно.")
