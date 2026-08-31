def test_get_me_requires_auth(client):
    response = client.get("/api/v1/users/me")
    assert response.status_code == 401


def test_get_me_returns_profile(client, admin_headers):
    response = client.get("/api/v1/users/me", headers=admin_headers)
    assert response.status_code == 200
    assert response.get_json()["data"]["email"] == "admin@shopsphere.test"


def test_update_me_changes_name_and_phone(client, admin_headers):
    response = client.put(
        "/api/v1/users/me", json={"name": "Brian K", "phone": "0798765432"}, headers=admin_headers
    )
    assert response.status_code == 200
    body = response.get_json()["data"]
    assert body["name"] == "Brian K"
    assert body["phone"] == "254798765432"


def test_update_me_rejects_invalid_phone(client, admin_headers):
    response = client.put("/api/v1/users/me", json={"phone": "not-a-phone"}, headers=admin_headers)
    assert response.status_code == 400


def test_change_password_requires_correct_current_password(client, admin_headers):
    response = client.post(
        "/api/v1/users/me/change-password",
        json={"current_password": "wrong", "new_password": "NewPassw0rd1"},
        headers=admin_headers,
    )
    assert response.status_code == 401


def test_change_password_success_and_relogin(client, admin_headers):
    response = client.post(
        "/api/v1/users/me/change-password",
        json={"current_password": "SuperSecret123", "new_password": "NewPassw0rd1"},
        headers=admin_headers,
    )
    assert response.status_code == 200

    login_response = client.post(
        "/api/v1/auth/login", json={"email": "admin@shopsphere.test", "password": "NewPassw0rd1"}
    )
    assert login_response.status_code == 200
