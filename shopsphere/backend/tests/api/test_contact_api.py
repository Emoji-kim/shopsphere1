def test_submit_contact_form(client):
    response = client.post(
        "/api/v1/contact",
        json={"name": "Jane", "email": "jane@example.com", "subject": "Question", "message": "Do you deliver to Ruaka?"},
    )
    assert response.status_code == 201
    assert response.get_json()["data"]["is_read"] is False


def test_submit_contact_form_requires_message(client):
    response = client.post("/api/v1/contact", json={"name": "Jane", "email": "jane@example.com"})
    assert response.status_code == 400


def test_contact_submission_creates_notification(client, admin_headers):
    client.post(
        "/api/v1/contact",
        json={"name": "Jane", "email": "jane@example.com", "message": "Hello"},
    )
    response = client.get("/api/v1/admin/notifications", headers=admin_headers)
    body = response.get_json()["data"]
    assert body["unread_count"] == 1
    assert body["items"][0]["type"] == "contact_message"


def test_admin_list_and_read_messages(client, admin_headers):
    submit = client.post(
        "/api/v1/contact", json={"name": "Jane", "email": "jane@example.com", "message": "Hello"}
    )
    message_id = submit.get_json()["data"]["id"]

    list_response = client.get("/api/v1/admin/contact-messages", headers=admin_headers)
    assert list_response.get_json()["data"]["pagination"]["total_items"] == 1

    detail_response = client.get(f"/api/v1/admin/contact-messages/{message_id}", headers=admin_headers)
    assert detail_response.get_json()["data"]["is_read"] is True


def test_admin_delete_message(client, admin_headers):
    submit = client.post(
        "/api/v1/contact", json={"name": "Jane", "email": "jane@example.com", "message": "Hello"}
    )
    message_id = submit.get_json()["data"]["id"]

    response = client.delete(f"/api/v1/admin/contact-messages/{message_id}", headers=admin_headers)
    assert response.status_code == 200


def test_contact_endpoints_require_admin(client):
    response = client.get("/api/v1/admin/contact-messages")
    assert response.status_code == 401
