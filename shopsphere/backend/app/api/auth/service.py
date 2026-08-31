import hashlib
import secrets
from datetime import datetime, timedelta, timezone

from flask import current_app
from flask_jwt_extended import create_access_token, create_refresh_token

from app.utils.exceptions import AuthenticationError, ValidationError, NotFoundError
from app.models.user import User, UserRole
from app.api.auth.repository import AuthRepository
from app.api.auth.validators import validate_registration_business_rules, validate_new_password
from app.integrations.email import EmailService
from app.validators.common import normalize_kenyan_phone


def _hash_token(raw_token: str) -> str:
    return hashlib.sha256(raw_token.encode()).hexdigest()


def _issue_tokens(user: User) -> dict:
    claims = {"role": user.role.value}
    return {
        "access_token": create_access_token(identity=user.id, additional_claims=claims),
        "refresh_token": create_refresh_token(identity=user.id, additional_claims=claims),
    }


class AuthService:
    @staticmethod
    def register(data: dict) -> dict:
        validate_registration_business_rules(data)
        phone = normalize_kenyan_phone(data["phone"])

        if AuthRepository.get_user_by_email(data["email"]):
            raise ValidationError("An account with this email already exists.")
        if AuthRepository.get_user_by_phone(phone):
            raise ValidationError("An account with this phone number already exists.")

        user = User(name=data["name"], email=data["email"], phone=phone, role=UserRole.CUSTOMER)
        user.set_password(data["password"])
        AuthRepository.create_user(user)

        EmailService.send_welcome(user.email, user.name)

        return {"user": user.to_dict(), **_issue_tokens(user)}

    @staticmethod
    def login(email: str, password: str) -> dict:
        user = AuthRepository.get_user_by_email(email)
        if not user or not user.check_password(password) or not user.is_active:
            raise AuthenticationError("Invalid email or password.")

        return {"user": user.to_dict(), **_issue_tokens(user)}

    @staticmethod
    def logout(access_jti: str, refresh_token: str = None):
        AuthRepository.revoke_token(access_jti)

        if not refresh_token:
            return

        # Best-effort: decode the refresh token to blocklist it too, so
        # "logout" actually ends the session instead of leaving a 30-day
        # refresh token valid. A malformed/already-expired refresh token
        # just means nothing more to revoke — not a reason to fail logout.
        from flask_jwt_extended import decode_token
        from jwt import PyJWTError

        try:
            payload = decode_token(refresh_token)
            AuthRepository.revoke_token(payload["jti"])
        except PyJWTError:
            pass

    @staticmethod
    def refresh(user_id: str, role: str) -> dict:
        access_token = create_access_token(identity=user_id, additional_claims={"role": role})
        return {"access_token": access_token}

    @staticmethod
    def forgot_password(email: str):
        user = AuthRepository.get_user_by_email(email)
        if not user:
            # Deliberately don't reveal whether the email exists.
            return

        raw_token = secrets.token_urlsafe(32)
        expires_at = datetime.now(timezone.utc) + timedelta(
            seconds=current_app.config["PASSWORD_RESET_TOKEN_MAX_AGE_SECONDS"]
        )
        AuthRepository.create_password_reset_token(user.id, _hash_token(raw_token), expires_at)
        EmailService.send_password_reset(user.email, raw_token)

    @staticmethod
    def reset_password(raw_token: str, new_password: str):
        validate_new_password(new_password)

        token_record = AuthRepository.get_reset_token_by_hash(_hash_token(raw_token))
        if not token_record or not token_record.is_valid:
            raise ValidationError("This password reset link is invalid or has expired.")

        from app.repositories.user_repository import UserRepository

        user = UserRepository.get_by_id(token_record.user_id)
        if not user:
            raise NotFoundError("Account not found.")

        user.set_password(new_password)
        AuthRepository.mark_reset_token_used(token_record)

        from app.extensions import db

        db.session.commit()
