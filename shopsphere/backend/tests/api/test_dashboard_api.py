def test_dashboard_overview_requires_admin(client):
    response = client.get("/api/v1/admin/dashboard")
    assert response.status_code == 401


def test_dashboard_overview_shape(client, admin_headers, published_product):
    headers = {"X-Guest-Cart-Token": "dash-token-1"}
    client.post("/api/v1/cart/items", json={"product_id": published_product.id, "quantity": 1}, headers=headers)
    client.post(
        "/api/v1/orders",
        json={
            "customer_name": "Jane", "customer_phone": "0712345678", "county": "Kiambu",
            "town": "Ruaka", "address": "x", "payment_method": "cod",
        },
        headers=headers,
    )

    response = client.get("/api/v1/admin/dashboard", headers=admin_headers)
    assert response.status_code == 200
    body = response.get_json()["data"]
    for key in (
        "todays_sales", "monthly_revenue", "orders_today", "pending_orders", "total_customers",
        "products_in_stock", "low_stock_products", "out_of_stock_products", "recent_orders",
        "recent_customers", "best_selling_products", "recent_activity",
    ):
        assert key in body
    assert body["orders_today"] == 1
    assert len(body["recent_orders"]) == 1


def test_dashboard_best_sellers_reflects_order_items(client, admin_headers, published_product):
    headers = {"X-Guest-Cart-Token": "dash-token-2"}
    client.post("/api/v1/cart/items", json={"product_id": published_product.id, "quantity": 3}, headers=headers)
    client.post(
        "/api/v1/orders",
        json={
            "customer_name": "Jane", "customer_phone": "0712345678", "county": "Kiambu",
            "town": "Ruaka", "address": "x", "payment_method": "cod",
        },
        headers=headers,
    )

    response = client.get("/api/v1/admin/dashboard", headers=admin_headers)
    best_sellers = response.get_json()["data"]["best_selling_products"]
    assert best_sellers[0]["product_id"] == published_product.id
    assert best_sellers[0]["total_quantity"] == 3
