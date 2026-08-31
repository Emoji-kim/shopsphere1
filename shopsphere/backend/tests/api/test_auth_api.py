from app.models.password_reset_token import PasswordResetToken
from app.extensions import db


def test_register_creates_customer_and_returns_tokens(client):
    response = client.post(
        "/api/v1/auth/register",
        json={
            "name": "Jane Wanjiru",
            "email": "jane@example.com",
            "phone": "0712345678",
            "password": "Passw0rd123",
        },
    )
    assert response.status_code == 201
    body = response.get_json()
    assert body["success"] is True
    assert body["data"]["user"]["role"] == "customer"
    assert "access_token" in body["data"]


def test_register_rejects_weak_password(client):
    response = client.post(
        "/api/v1/auth/register",
        json={"name": "Jane", "email": "jane2@example.com", "phone": "0712345679", "password": "short"},
    )
    assert response.status_code == 400
    assert response.get_json()["success"] is False


def test_register_rejects_duplicate_email(client):
    payload = {"name": "Jane", "email": "dupe@example.com", "phone": "0712345670", "password": "Passw0rd123"}
    first = client.post("/api/v1/auth/register", json=payload)
    assert first.status_code == 201

    payload["phone"] = "0712345671"
    second = client.post("/api/v1/auth/register", json=payload)
    assert second.status_code == 400


def test_login_success(client, admin_user):
    response = client.post(
        "/api/v1/auth/login", json={"email": "admin@shopsphere.test", "password": "SuperSecret123"}
    )
    assert response.status_code == 200
    assert response.get_json()["data"]["user"]["role"] == "admin"


def test_login_wrong_password(client, admin_user):
    response = client.post(
        "/api/v1/auth/login", json={"email": "admin@shopsphere.test", "password": "wrong"}
    )
    assert response.status_code == 401
    assert response.get_json()["success"] is False


def test_logout_revokes_access_token(client, admin_headers):
    logout_response = client.post("/api/v1/auth/logout", headers=admin_headers)
    assert logout_response.status_code == 200

    # Same token should now be rejected.
    me_response = client.get("/api/v1/users/me", headers=admin_headers)
    assert me_response.status_code == 401


def test_logout_also_revokes_refresh_token_when_provided(client, admin_tokens):
    access_headers = {"Authorization": f"Bearer {admin_tokens['access_token']}"}
    refresh_token = admin_tokens["refresh_token"]

    logout_response = client.post(
        "/api/v1/auth/logout", json={"refresh_token": refresh_token}, headers=access_headers
    )
    assert logout_response.status_code == 200

    # The refresh token should no longer be usable to mint a new access
    # token — this is the gap that used to let a "logged out" session
    # keep working for up to 30 days.
    refresh_response = client.post(
        "/api/v1/auth/refresh", headers={"Authorization": f"Bearer {refresh_token}"}
    )
    assert refresh_response.status_code == 401


def test_logout_without_refresh_token_still_succeeds(client, admin_headers):
    # Backward compatible: omitting refresh_token just revokes the access token.
    response = client.post("/api/v1/auth/logout", json={}, headers=admin_headers)
    assert response.status_code == 200


def test_refresh_issues_new_access_token(client, admin_tokens):
    response = client.post(
        "/api/v1/auth/refresh",
        headers={"Authorization": f"Bearer {admin_tokens['refresh_token']}"},
    )
    assert response.status_code == 200
    assert "access_token" in response.get_json()["data"]


def test_forgot_password_always_returns_generic_message(client, admin_user):
    known = client.post("/api/v1/auth/forgot-password", json={"email": "admin@shopsphere.test"})
    unknown = client.post("/api/v1/auth/forgot-password", json={"email": "nobody@example.com"})
    assert known.status_code == 200
    assert unknown.status_code == 200
    assert known.get_json()["message"] == unknown.get_json()["message"]


def test_reset_password_end_to_end(client, admin_user, app):
    client.post("/api/v1/auth/forgot-password", json={"email": "admin@shopsphere.test"})

    # Simulate reading the raw token "from email" — service only stores the
    # hash, so pull it out directly for the test via a monkeypatch-free trick:
    # re-derive isn't possible, so instead call the service directly here.
    from app.api.auth.service import AuthService, _hash_token

    raw_token = "test-raw-token-value"
    from datetime import datetime, timedelta, timezone
    from app.api.auth.repository import AuthRepository

    AuthRepository.create_password_reset_token(
        admin_user.id, _hash_token(raw_token), datetime.now(timezone.utc) + timedelta(hours=1)
    )

    response = client.post(
        "/api/v1/auth/reset-password", json={"token": raw_token, "new_password": "NewPassw0rd1"}
    )
    assert response.status_code == 200

    login_response = client.post(
        "/api/v1/auth/login", json={"email": "admin@shopsphere.test", "password": "NewPassw0rd1"}
    )
    assert login_response.status_code == 200


def test_reset_password_rejects_expired_token(client, admin_user):
    from app.api.auth.repository import AuthRepository
    from app.api.auth.service import _hash_token
    from datetime import datetime, timedelta, timezone

    raw_token = "expired-token"
    AuthRepository.create_password_reset_token(
        admin_user.id, _hash_token(raw_token), datetime.now(timezone.utc) - timedelta(hours=1)
    )

    response = client.post(
        "/api/v1/auth/reset-password", json={"token": raw_token, "new_password": "NewPassw0rd1"}
    )
    assert response.status_code == 400
