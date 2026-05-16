import tempfile
from pathlib import Path

import pytest
from werkzeug.security import generate_password_hash

from app import create_app
from app.extensions import db
from app.models.account import Account
from app.models.user import User
from app.utils.helpers import generate_account_number


class TestConfig:
    TESTING = True
    SECRET_KEY = "test-secret"
    WTF_CSRF_ENABLED = False
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"
    SQLALCHEMY_TRACK_MODIFICATIONS = False


@pytest.fixture()
def app():
    app = create_app(TestConfig)
    with app.app_context():
        db.create_all()

        admin = User(
            full_name="Админ",
            email="admin@test.com",
            password_hash=generate_password_hash("Admin123!"),
            role="admin",
        )
        sender = User(
            full_name="Отправитель",
            email="sender@test.com",
            password_hash=generate_password_hash("User123!"),
            role="user",
        )
        recipient = User(
            full_name="Получатель",
            email="recipient@test.com",
            password_hash=generate_password_hash("User123!"),
            role="user",
        )
        db.session.add_all([admin, sender, recipient])
        db.session.flush()

        db.session.add_all(
            [
                Account(user_id=admin.id, account_number=generate_account_number(admin.id), balance=500000.00),
                Account(user_id=sender.id, account_number=generate_account_number(sender.id), balance=10000.00),
                Account(user_id=recipient.id, account_number=generate_account_number(recipient.id), balance=2500.00),
            ]
        )
        db.session.commit()
        yield app
        db.session.remove()
        db.drop_all()


@pytest.fixture()
def client(app):
    return app.test_client()
