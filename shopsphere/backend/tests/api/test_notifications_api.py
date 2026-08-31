def _place_cod_order(client, product, token="notif-token-1"):
    headers = {"X-Guest-Cart-Token": token}
    client.post("/api/v1/cart/items", json={"product_id": product.id, "quantity": 1}, headers=headers)
    payload = {
        "customer_name": "Jane", "customer_phone": "0712345678", "county": "Kiambu",
        "town": "Ruaka", "address": "x", "payment_method": "cod",
    }
    return client.post("/api/v1/orders", json=payload, headers=headers).get_json()["data"]


def test_new_order_creates_notification(client, admin_headers, published_product):
    _place_cod_order(client, published_product)
    response = client.get("/api/v1/admin/notifications", headers=admin_headers)
    body = response.get_json()["data"]
    assert body["unread_count"] == 1
    assert body["items"][0]["type"] == "new_order"


def test_cod_mark_paid_creates_payment_received_notification(client, admin_headers, published_product):
    order = _place_cod_order(client, published_product)
    payment_id = client.get(f"/api/v1/admin/payments/order/{order['id']}", headers=admin_headers).get_json()["data"][0]["id"]
    client.post(f"/api/v1/admin/payments/{payment_id}/mark-paid", headers=admin_headers)

    response = client.get("/api/v1/admin/notifications", headers=admin_headers)
    types = [n["type"] for n in response.get_json()["data"]["items"]]
    assert "payment_received" in types


def test_mark_notification_read(client, admin_headers, published_product):
    _place_cod_order(client, published_product)
    notif_id = client.get("/api/v1/admin/notifications", headers=admin_headers).get_json()["data"]["items"][0]["id"]

    response = client.patch(f"/api/v1/admin/notifications/{notif_id}/read", headers=admin_headers)
    assert response.get_json()["data"]["is_read"] is True

    list_response = client.get("/api/v1/admin/notifications", headers=admin_headers)
    assert list_response.get_json()["data"]["unread_count"] == 0


def test_mark_all_read(client, admin_headers, published_product):
    _place_cod_order(client, published_product, token="notif-token-2")
    _place_cod_order(client, published_product, token="notif-token-3")

    response = client.post("/api/v1/admin/notifications/mark-all-read", headers=admin_headers)
    assert response.status_code == 200

    list_response = client.get("/api/v1/admin/notifications", headers=admin_headers)
    assert list_response.get_json()["data"]["unread_count"] == 0


def test_notifications_require_admin(client):
    response = client.get("/api/v1/admin/notifications")
    assert response.status_code == 401
