def _place_paid_order(client, product, token):
    headers = {"X-Guest-Cart-Token": token}
    client.post("/api/v1/cart/items", json={"product_id": product.id, "quantity": 1}, headers=headers)
    payload = {
        "customer_name": "Jane", "customer_phone": "0712345678", "county": "Kiambu",
        "town": "Ruaka", "address": "x", "payment_method": "cod",
    }
    return client.post("/api/v1/orders", json=payload, headers=headers).get_json()["data"]


def test_sales_report_daily_bucket(client, admin_headers, published_product):
    _place_paid_order(client, published_product, "report-token-1")

    response = client.get("/api/v1/admin/reports/sales?period=daily", headers=admin_headers)
    assert response.status_code == 200
    # COD orders start unpaid — sales report only counts PAID orders, so an
    # unconfirmed COD order contributes nothing yet.
    assert response.get_json()["data"] == []


def test_sales_report_counts_paid_orders(client, admin_headers, published_product):
    order = _place_paid_order(client, published_product, "report-token-2")

    payments = client.get(f"/api/v1/admin/payments/order/{order['id']}", headers=admin_headers).get_json()["data"]
    client.post(f"/api/v1/admin/payments/{payments[0]['id']}/mark-paid", headers=admin_headers)

    response = client.get("/api/v1/admin/reports/sales?period=daily", headers=admin_headers)
    data = response.get_json()["data"]
    assert len(data) == 1
    assert data[0]["order_count"] == 1


def test_sales_report_rejects_invalid_period(client, admin_headers):
    response = client.get("/api/v1/admin/reports/sales?period=hourly", headers=admin_headers)
    assert response.status_code == 400


def test_payment_methods_report(client, admin_headers, published_product):
    order = _place_paid_order(client, published_product, "report-token-3")
    payments = client.get(f"/api/v1/admin/payments/order/{order['id']}", headers=admin_headers).get_json()["data"]
    client.post(f"/api/v1/admin/payments/{payments[0]['id']}/mark-paid", headers=admin_headers)

    response = client.get("/api/v1/admin/reports/payment-methods", headers=admin_headers)
    assert response.status_code == 200
    methods = [row["method"] for row in response.get_json()["data"]]
    assert "cod" in methods
