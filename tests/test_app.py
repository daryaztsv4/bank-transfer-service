from decimal import Decimal

from app.models.account import Account
from app.models.transfer import Transfer
from app.models.user import User


def login(client, email, password):
    return client.post(
        "/auth/login",
        data={"email": email, "password": password},
        follow_redirects=True,
    )


def test_registration(client, app):
    response = client.post(
        "/auth/register",
        data={
            "full_name": "Новый Пользователь",
            "email": "newuser@example.com",
            "password": "Password123",
            "confirm_password": "Password123",
        },
        follow_redirects=True,
    )
    assert response.status_code == 200
    assert "Регистрация прошла успешно" in response.get_data(as_text=True)

    with app.app_context():
        user = User.query.filter_by(email="newuser@example.com").first()
        assert user is not None
        assert user.account is not None


def test_login_and_dashboard(client):
    response = login(client, "sender@test.com", "User123!")
    assert response.status_code == 200
    assert "Личный кабинет" in response.get_data(as_text=True)


def test_transfer_flow(client, app):
    login(client, "sender@test.com", "User123!")

    with app.app_context():
        recipient = User.query.filter_by(email="recipient@test.com").first()
        sender = User.query.filter_by(email="sender@test.com").first()
        recipient_account = recipient.account.account_number
        sender_balance_before = Decimal(str(sender.account.balance))
        recipient_balance_before = Decimal(str(recipient.account.balance))

    response = client.post(
        "/transfers/new",
        data={
            "recipient_account_number": recipient_account,
            "amount": "1500.00",
            "comment": "Тестовый перевод",
        },
        follow_redirects=True,
    )
    assert response.status_code == 200
    assert "Подтверждение перевода" in response.get_data(as_text=True)

    response = client.post("/transfers/confirm", data={}, follow_redirects=True)
    assert response.status_code == 200
    assert "Перевод выполнен успешно" in response.get_data(as_text=True)

    with app.app_context():
        sender = User.query.filter_by(email="sender@test.com").first()
        recipient = User.query.filter_by(email="recipient@test.com").first()
        transfer = Transfer.query.first()
        assert transfer is not None
        assert Decimal(str(sender.account.balance)) == sender_balance_before - Decimal("1500.00")
        assert Decimal(str(recipient.account.balance)) == recipient_balance_before + Decimal("1500.00")


def test_transfer_rejects_insufficient_funds(client, app):
    login(client, "sender@test.com", "User123!")

    with app.app_context():
        recipient = User.query.filter_by(email="recipient@test.com").first()
        recipient_account = recipient.account.account_number

    response = client.post(
        "/transfers/new",
        data={
            "recipient_account_number": recipient_account,
            "amount": "999999.00",
            "comment": "Слишком большая сумма",
        },
        follow_redirects=True,
    )
    assert response.status_code == 200
    assert "Недостаточно средств" in response.get_data(as_text=True)

    with app.app_context():
        assert Transfer.query.count() == 0


def test_admin_panel_access(client):
    login(client, "admin@test.com", "Admin123!")
    response = client.get("/admin/", follow_redirects=True)
    assert response.status_code == 200
    assert "Административная панель" in response.get_data(as_text=True)


def test_non_admin_forbidden(client):
    login(client, "sender@test.com", "User123!")
    response = client.get("/admin/")
    assert response.status_code == 403
