from datetime import datetime, timezone

from app.extensions import db
from app.models.token_blocklist import TokenBlocklist
from app.models.password_reset_token import PasswordResetToken
from app.repositories.user_repository import UserRepository


class AuthRepository:
    # User lookups delegate to the shared repository — auth doesn't own
    # the User model, it just needs it for register/login.
    get_user_by_email = staticmethod(UserRepository.get_by_email)
    get_user_by_phone = staticmethod(UserRepository.get_by_phone)
    create_user = staticmethod(UserRepository.create)

    @staticmethod
    def revoke_token(jti: str):
        if TokenBlocklist.query.filter_by(jti=jti).first():
            return  # Already revoked — logout is safe to call more than once.
        db.session.add(TokenBlocklist(jti=jti))
        db.session.commit()

    @staticmethod
    def create_password_reset_token(user_id: str, token_hash: str, expires_at) -> PasswordResetToken:
        token = PasswordResetToken(user_id=user_id, token_hash=token_hash, expires_at=expires_at)
        db.session.add(token)
        db.session.commit()
        return token

    @staticmethod
    def get_reset_token_by_hash(token_hash: str):
        return PasswordResetToken.query.filter_by(token_hash=token_hash).first()

    @staticmethod
    def mark_reset_token_used(token: PasswordResetToken):
        token.used_at = datetime.now(timezone.utc)
        db.session.commit()
