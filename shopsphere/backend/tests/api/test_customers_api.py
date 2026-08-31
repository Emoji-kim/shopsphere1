def _place_order(client, product, token="cust-token-1"):
    headers = {"X-Guest-Cart-Token": token}
    client.post("/api/v1/cart/items", json={"product_id": product.id, "quantity": 1}, headers=headers)
    payload = {
        "customer_name": "Jane Wanjiru", "customer_phone": "0712345678", "county": "Kiambu",
        "town": "Ruaka", "address": "x", "payment_method": "cod",
    }
    return client.post("/api/v1/orders", json=payload, headers=headers)


def test_list_customers(client, admin_headers, customer_user):
    response = client.get("/api/v1/admin/customers", headers=admin_headers)
    assert response.status_code == 200
    assert response.get_json()["data"]["pagination"]["total_items"] == 1


def test_list_customers_search(client, admin_headers, customer_user):
    response = client.get("/api/v1/admin/customers?search=Jane", headers=admin_headers)
    assert response.get_json()["data"]["pagination"]["total_items"] == 1

    response = client.get("/api/v1/admin/customers?search=Nobody", headers=admin_headers)
    assert response.get_json()["data"]["pagination"]["total_items"] == 0


def test_get_customer_detail_includes_order_stats(client, admin_headers, customer_user, published_product):
    headers = {"X-Guest-Cart-Token": "cust-detail-token"}
    client.post("/api/v1/cart/items", json={"product_id": published_product.id, "quantity": 1}, headers=headers)
    # Log in as the customer so the order is attributed to their account.
    login = client.post(
        "/api/v1/auth/login", json={"email": customer_user.email, "password": "CustomerPass123"}
    )
    token = login.get_json()["data"]["access_token"]
    auth_headers = {"Authorization": f"Bearer {token}", "X-Guest-Cart-Token": "cust-detail-token"}
    client.post("/api/v1/cart/merge", headers=auth_headers)
    client.post(
        "/api/v1/orders",
        json={
            "customer_name": "Jane", "customer_phone": "0712345678", "county": "Kiambu",
            "town": "Ruaka", "address": "x", "payment_method": "cod",
        },
        headers={"Authorization": f"Bearer {token}"},
    )

    response = client.get(f"/api/v1/admin/customers/{customer_user.id}", headers=admin_headers)
    assert response.status_code == 200
    body = response.get_json()["data"]
    assert body["order_count"] == 1
    assert len(body["recent_orders"]) == 1


def test_update_customer_status(client, admin_headers, customer_user):
    response = client.patch(
        f"/api/v1/admin/customers/{customer_user.id}/status", json={"is_active": False}, headers=admin_headers
    )
    assert response.status_code == 200
    assert response.get_json()["data"]["is_active"] is False


def test_customer_endpoints_require_admin(client, customer_headers):
    response = client.get("/api/v1/admin/customers", headers=customer_headers)
    assert response.status_code == 403
