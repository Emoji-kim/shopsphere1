def test_public_settings_returns_defaults(client):
    response = client.get("/api/v1/settings")
    assert response.status_code == 200
    body = response.get_json()["data"]
    assert body["business_name"] == "ShopSphere"
    assert body["currency"] == "KES"
    # Operational figures are not exposed publicly.
    assert "tax_rate_percent" not in body
    assert "default_delivery_fee" not in body


def test_admin_settings_includes_full_fields(client, admin_headers):
    response = client.get("/api/v1/admin/settings", headers=admin_headers)
    assert response.status_code == 200
    body = response.get_json()["data"]
    assert "default_delivery_fee" in body
    assert "tax_rate_percent" in body


def test_admin_can_update_settings(client, admin_headers):
    response = client.put(
        "/api/v1/admin/settings",
        json={"business_name": "Brian's Store", "whatsapp_number": "254712345678", "default_delivery_fee": 300},
        headers=admin_headers,
    )
    assert response.status_code == 200
    body = response.get_json()["data"]
    assert body["business_name"] == "Brian's Store"
    assert body["default_delivery_fee"] == 300.0

    public_response = client.get("/api/v1/settings")
    assert public_response.get_json()["data"]["business_name"] == "Brian's Store"


def test_settings_update_requires_admin(client):
    response = client.put("/api/v1/admin/settings", json={"business_name": "Hacked"})
    assert response.status_code == 401


def test_checkout_uses_updated_delivery_fee(client, admin_headers, published_product):
    client.put("/api/v1/admin/settings", json={"default_delivery_fee": 500}, headers=admin_headers)

    headers = {"X-Guest-Cart-Token": "settings-checkout-token"}
    client.post("/api/v1/cart/items", json={"product_id": published_product.id, "quantity": 1}, headers=headers)
    response = client.post(
        "/api/v1/orders",
        json={
            "customer_name": "Jane", "customer_phone": "0712345678", "county": "Kiambu",
            "town": "Ruaka", "address": "x", "payment_method": "cod",
        },
        headers=headers,
    )
    assert response.get_json()["data"]["delivery_fee"] == 500.0
