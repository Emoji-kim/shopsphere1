import pytest

from app.config import TestingConfig


@pytest.fixture()
def rate_limited_client(monkeypatch):
    """
    The standard `app`/`client` fixtures run with RATELIMIT_ENABLED=False
    (see TestingConfig) so the rest of the suite can hammer endpoints
    without tripping limits meant for production abuse patterns. This
    fixture flips it on for the handful of tests that need to prove the
    limiter itself actually engages.
    """
    monkeypatch.setattr(TestingConfig, "RATELIMIT_ENABLED", True)

    from app import create_app
    from app.extensions import db

    application = create_app("testing")
    with application.app_context():
        db.create_all()
        yield application.test_client()
        db.session.remove()
        db.drop_all()


def test_contact_form_rate_limit_engages(rate_limited_client):
    for i in range(5):
        response = rate_limited_client.post(
            "/api/v1/contact", json={"name": "Test", "email": f"rl{i}@example.com", "message": "hi"}
        )
        assert response.status_code == 201

    blocked = rate_limited_client.post(
        "/api/v1/contact", json={"name": "Test", "email": "rl-blocked@example.com", "message": "hi"}
    )
    assert blocked.status_code == 429


def test_register_rate_limit_engages(rate_limited_client):
    for i in range(10):
        response = rate_limited_client.post(
            "/api/v1/auth/register",
            json={"name": "Test", "email": f"reg{i}@example.com", "phone": f"07{i:08d}", "password": "Passw0rd123"},
        )
        assert response.status_code == 201

    blocked = rate_limited_client.post(
        "/api/v1/auth/register",
        json={"name": "Test", "email": "reg-blocked@example.com", "phone": "0799999999", "password": "Passw0rd123"},
    )
    assert blocked.status_code == 429


def test_order_tracking_rate_limit_engages(rate_limited_client):
    for _ in range(15):
        response = rate_limited_client.get("/api/v1/orders/SS-20260101-00000?phone=0712345678")
        assert response.status_code == 404  # no such order — the point is it's not rate-limited yet

    blocked = rate_limited_client.get("/api/v1/orders/SS-20260101-00000?phone=0712345678")
    assert blocked.status_code == 429


def test_checkout_rate_limit_engages(rate_limited_client):
    payload = {
        "customer_name": "Jane", "customer_phone": "0712345678", "county": "Kiambu",
        "town": "Ruaka", "address": "x", "payment_method": "cod",
    }
    for _ in range(10):
        response = rate_limited_client.post(
            "/api/v1/orders", json=payload, headers={"X-Guest-Cart-Token": "rl-checkout"}
        )
        assert response.status_code == 400  # empty cart — the point is it's not rate-limited yet

    blocked = rate_limited_client.post(
        "/api/v1/orders", json=payload, headers={"X-Guest-Cart-Token": "rl-checkout"}
    )
    assert blocked.status_code == 429
