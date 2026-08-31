from app.models.user import User
from app.repositories.base import BaseRepository


class UserRepository(BaseRepository):
    model = User

    @classmethod
    def get_by_email(cls, email: str):
        return User.query.filter_by(email=email, is_deleted=False).first()

    @classmethod
    def get_by_phone(cls, phone: str):
        return User.query.filter_by(phone=phone, is_deleted=False).first()
