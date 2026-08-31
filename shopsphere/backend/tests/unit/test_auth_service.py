import pytest

from app.api.auth.service import AuthService
from app.utils.exceptions import AuthenticationError, ValidationError


def test_register_hashes_password_not_plaintext(app):
    result = AuthService.register(
        {"name": "Test User", "email": "hash@example.com", "phone": "0711111111", "password": "Passw0rd123"}
    )
    from app.repositories.user_repository import UserRepository

    user = UserRepository.get_by_id(result["user"]["id"])
    assert user.password_hash != "Passw0rd123"
    assert user.check_password("Passw0rd123")


def test_register_rejects_weak_password_before_hitting_db(app):
    with pytest.raises(ValidationError):
        AuthService.register(
            {"name": "Test User", "email": "weak@example.com", "phone": "0722222222", "password": "abc"}
        )


def test_login_raises_on_inactive_account(app):
    AuthService.register(
        {"name": "Inactive", "email": "inactive@example.com", "phone": "0733333333", "password": "Passw0rd123"}
    )
    from app.repositories.user_repository import UserRepository
    from app.extensions import db

    user = UserRepository.get_by_email("inactive@example.com")
    user.is_active = False
    db.session.commit()

    with pytest.raises(AuthenticationError):
        AuthService.login("inactive@example.com", "Passw0rd123")


def test_revoke_token_is_idempotent(app):
    from app.api.auth.repository import AuthRepository
    from app.models.token_blocklist import TokenBlocklist

    AuthRepository.revoke_token("same-jti-twice")
    AuthRepository.revoke_token("same-jti-twice")  # must not raise a unique-constraint error

    assert TokenBlocklist.query.filter_by(jti="same-jti-twice").count() == 1


def test_logout_ignores_a_malformed_refresh_token(app):
    # A garbage refresh_token shouldn't blow up logout — it just means
    # there's nothing valid to revoke beyond the access token.
    AuthService.logout("some-access-jti", refresh_token="not-a-real-jwt")
