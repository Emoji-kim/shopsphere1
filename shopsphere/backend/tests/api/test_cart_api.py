def test_guest_cart_starts_empty_and_returns_a_token(client):
    response = client.get("/api/v1/cart")
    assert response.status_code == 200
    body = response.get_json()["data"]
    assert body["items"] == []
    assert "guest_token" in body


def test_cart_response_includes_delivery_fee_estimate(client, published_product):
    response = client.post(
        "/api/v1/cart/items",
        json={"product_id": published_product.id, "quantity": 2},
        headers={"X-Guest-Cart-Token": "delivery-estimate-token"},
    )
    body = response.get_json()["data"]
    assert body["estimated_delivery_fee"] == 250.0  # matches BusinessSetting's seeded default
    assert body["estimated_total"] == body["subtotal"] + body["estimated_delivery_fee"]


def test_guest_can_add_item_and_reuses_token(client, published_product):
    first = client.get("/api/v1/cart")
    token = first.get_json()["data"]["guest_token"]

    response = client.post(
        "/api/v1/cart/items",
        json={"product_id": published_product.id, "quantity": 2},
        headers={"X-Guest-Cart-Token": token},
    )
    assert response.status_code == 200
    body = response.get_json()["data"]
    assert body["items"][0]["quantity"] == 2
    assert body["subtotal"] == published_product.price * 2


def test_add_item_rejects_more_than_available_stock(client, published_product):
    response = client.post(
        "/api/v1/cart/items",
        json={"product_id": published_product.id, "quantity": 999},
        headers={"X-Guest-Cart-Token": "test-token-1"},
    )
    assert response.status_code == 400


def test_adding_same_product_twice_combines_quantity(client, published_product):
    headers = {"X-Guest-Cart-Token": "test-token-2"}
    client.post("/api/v1/cart/items", json={"product_id": published_product.id, "quantity": 2}, headers=headers)
    response = client.post(
        "/api/v1/cart/items", json={"product_id": published_product.id, "quantity": 3}, headers=headers
    )
    assert response.get_json()["data"]["items"][0]["quantity"] == 5


def test_update_item_quantity(client, published_product):
    headers = {"X-Guest-Cart-Token": "test-token-3"}
    add_response = client.post(
        "/api/v1/cart/items", json={"product_id": published_product.id, "quantity": 1}, headers=headers
    )
    item_id = add_response.get_json()["data"]["items"][0]["id"]

    response = client.put(f"/api/v1/cart/items/{item_id}", json={"quantity": 4}, headers=headers)
    assert response.get_json()["data"]["items"][0]["quantity"] == 4


def test_remove_item(client, published_product):
    headers = {"X-Guest-Cart-Token": "test-token-4"}
    add_response = client.post(
        "/api/v1/cart/items", json={"product_id": published_product.id, "quantity": 1}, headers=headers
    )
    item_id = add_response.get_json()["data"]["items"][0]["id"]

    response = client.delete(f"/api/v1/cart/items/{item_id}", headers=headers)
    assert response.get_json()["data"]["items"] == []


def test_clear_cart(client, published_product):
    headers = {"X-Guest-Cart-Token": "test-token-5"}
    client.post("/api/v1/cart/items", json={"product_id": published_product.id, "quantity": 1}, headers=headers)
    response = client.delete("/api/v1/cart", headers=headers)
    assert response.status_code == 200

    cart_response = client.get("/api/v1/cart", headers=headers)
    assert cart_response.get_json()["data"]["items"] == []


def test_logged_in_customer_cart_persists_across_requests(client, published_product, customer_headers):
    client.post(
        "/api/v1/cart/items", json={"product_id": published_product.id, "quantity": 2}, headers=customer_headers
    )
    response = client.get("/api/v1/cart", headers=customer_headers)
    assert response.get_json()["data"]["items"][0]["quantity"] == 2


def test_merge_guest_cart_into_user_cart_on_login(client, published_product, customer_user):
    guest_headers = {"X-Guest-Cart-Token": "guest-merge-token"}
    client.post(
        "/api/v1/cart/items", json={"product_id": published_product.id, "quantity": 2}, headers=guest_headers
    )

    login_response = client.post(
        "/api/v1/auth/login", json={"email": customer_user.email, "password": "CustomerPass123"}
    )
    access_token = login_response.get_json()["data"]["access_token"]
    auth_headers = {"Authorization": f"Bearer {access_token}", "X-Guest-Cart-Token": "guest-merge-token"}

    merge_response = client.post("/api/v1/cart/merge", headers=auth_headers)
    assert merge_response.get_json()["data"]["items"][0]["quantity"] == 2

    # Cart persists under the user going forward, without the guest header.
    response = client.get("/api/v1/cart", headers={"Authorization": f"Bearer {access_token}"})
    assert response.get_json()["data"]["items"][0]["quantity"] == 2
