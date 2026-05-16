from app.models.user import User


class UserRepository:
    @staticmethod
    def get_by_email(email: str):
        return User.query.filter_by(email=email.lower().strip()).first()

    @staticmethod
    def get_all():
        return User.query.order_by(User.created_at.desc()).all()
