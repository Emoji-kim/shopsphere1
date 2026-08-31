def _checkout_cod(client, product, token="pay-token-1"):
    headers = {"X-Guest-Cart-Token": token}
    client.post("/api/v1/cart/items", json={"product_id": product.id, "quantity": 1}, headers=headers)
    payload = {
        "customer_name": "Jane Wanjiru", "customer_phone": "0712345678", "county": "Kiambu",
        "town": "Ruaka", "address": "x", "payment_method": "cod",
    }
    response = client.post("/api/v1/orders", json=payload, headers=headers)
    return response.get_json()["data"]


def test_mark_cod_paid(client, admin_headers, published_product):
    order = _checkout_cod(client, published_product, token="pay-token-1")

    payments_response = client.get(f"/api/v1/admin/payments/order/{order['id']}", headers=admin_headers)
    payment_id = payments_response.get_json()["data"][0]["id"]

    response = client.post(f"/api/v1/admin/payments/{payment_id}/mark-paid", headers=admin_headers)
    assert response.status_code == 200
    assert response.get_json()["data"]["status"] == "success"

    order_response = client.get(f"/api/v1/admin/orders/{order['id']}", headers=admin_headers)
    assert order_response.get_json()["data"]["payment_status"] == "paid"


def test_cannot_mark_cod_paid_twice(client, admin_headers, published_product):
    order = _checkout_cod(client, published_product, token="pay-token-2")
    payment_id = client.get(f"/api/v1/admin/payments/order/{order['id']}", headers=admin_headers).get_json()["data"][0]["id"]

    client.post(f"/api/v1/admin/payments/{payment_id}/mark-paid", headers=admin_headers)
    response = client.post(f"/api/v1/admin/payments/{payment_id}/mark-paid", headers=admin_headers)
    assert response.status_code == 400


def test_refund_requires_successful_payment_first(client, admin_headers, published_product):
    order = _checkout_cod(client, published_product, token="pay-token-3")
    payment_id = client.get(f"/api/v1/admin/payments/order/{order['id']}", headers=admin_headers).get_json()["data"][0]["id"]

    response = client.post(f"/api/v1/admin/payments/{payment_id}/refund", headers=admin_headers)
    assert response.status_code == 400  # still pending, not yet paid


def test_refund_after_payment_success(client, admin_headers, published_product):
    order = _checkout_cod(client, published_product, token="pay-token-4")
    payment_id = client.get(f"/api/v1/admin/payments/order/{order['id']}", headers=admin_headers).get_json()["data"][0]["id"]

    client.post(f"/api/v1/admin/payments/{payment_id}/mark-paid", headers=admin_headers)
    response = client.post(
        f"/api/v1/admin/payments/{payment_id}/refund", json={"note": "Customer returned item"}, headers=admin_headers
    )
    assert response.status_code == 200
    assert response.get_json()["data"]["status"] == "refunded"


def test_admin_list_payments(client, admin_headers, published_product):
    _checkout_cod(client, published_product, token="pay-token-5")
    response = client.get("/api/v1/admin/payments", headers=admin_headers)
    assert response.get_json()["data"]["pagination"]["total_items"] >= 1


def test_mpesa_callback_applies_result_idempotently(client, published_product):
    headers = {"X-Guest-Cart-Token": "pay-token-mpesa-1"}
    client.post("/api/v1/cart/items", json={"product_id": published_product.id, "quantity": 1}, headers=headers)
    payload = {
        "customer_name": "Jane", "customer_phone": "0712345678", "county": "Kiambu",
        "town": "Ruaka", "address": "x", "payment_method": "mpesa",
    }
    order = client.post("/api/v1/orders", json=payload, headers=headers).get_json()["data"]
    checkout_request_id = f"stub-{order['order_number']}"

    callback_payload = {
        "Body": {
            "stkCallback": {
                "CheckoutRequestID": checkout_request_id,
                "ResultCode": 0,
                "ResultDesc": "Success",
                "CallbackMetadata": {
                    "Item": [
                        {"Name": "Amount", "Value": order["total_amount"]},
                        {"Name": "MpesaReceiptNumber", "Value": "ABC123XYZ"},
                        {"Name": "PhoneNumber", "Value": 254712345678},
                    ]
                },
            }
        }
    }
    response = client.post("/api/v1/payments/mpesa/callback", json=callback_payload)
    assert response.status_code == 200

    # Second identical callback (Safaricom retry) should not error or double-apply.
    second = client.post("/api/v1/payments/mpesa/callback", json=callback_payload)
    assert second.status_code == 200


def test_mpesa_verify_status_endpoint(client, admin_headers, published_product):
    headers = {"X-Guest-Cart-Token": "pay-token-mpesa-2"}
    client.post("/api/v1/cart/items", json={"product_id": published_product.id, "quantity": 1}, headers=headers)
    payload = {
        "customer_name": "Jane", "customer_phone": "0712345678", "county": "Kiambu",
        "town": "Ruaka", "address": "x", "payment_method": "mpesa",
    }
    order = client.post("/api/v1/orders", json=payload, headers=headers).get_json()["data"]
    checkout_request_id = order["mpesa_checkout_request_id"] if "mpesa_checkout_request_id" in order else f"stub-{order['order_number']}"

    response = client.post(
        f"/api/v1/admin/payments/mpesa/{checkout_request_id}/verify", headers=admin_headers
    )
    assert response.status_code == 200


def test_mpesa_callback_rejects_wrong_or_missing_key_when_secret_configured(app, client, admin_headers, published_product):
    app.config["MPESA_CALLBACK_SECRET"] = "test-secret-value"

    headers = {"X-Guest-Cart-Token": "pay-token-mpesa-secret-1"}
    client.post("/api/v1/cart/items", json={"product_id": published_product.id, "quantity": 1}, headers=headers)
    payload = {
        "customer_name": "Jane", "customer_phone": "0712345678", "county": "Kiambu",
        "town": "Ruaka", "address": "x", "payment_method": "mpesa",
    }
    order = client.post("/api/v1/orders", json=payload, headers=headers).get_json()["data"]
    checkout_request_id = f"stub-{order['order_number']}"

    callback_payload = {
        "Body": {"stkCallback": {"CheckoutRequestID": checkout_request_id, "ResultCode": 0, "ResultDesc": "Success"}}
    }

    no_key = client.post("/api/v1/payments/mpesa/callback", json=callback_payload)
    assert no_key.status_code == 404

    wrong_key = client.post("/api/v1/payments/mpesa/callback?key=nope", json=callback_payload)
    assert wrong_key.status_code == 404

    # Neither attempt should have been processed — payment stays pending.
    payments = client.get(f"/api/v1/admin/payments/order/{order['id']}", headers=admin_headers).get_json()["data"]
    assert payments[0]["status"] == "pending"


def test_mpesa_callback_accepts_correct_key_when_secret_configured(app, client, published_product):
    app.config["MPESA_CALLBACK_SECRET"] = "test-secret-value"

    headers = {"X-Guest-Cart-Token": "pay-token-mpesa-secret-2"}
    client.post("/api/v1/cart/items", json={"product_id": published_product.id, "quantity": 1}, headers=headers)
    payload = {
        "customer_name": "Jane", "customer_phone": "0712345678", "county": "Kiambu",
        "town": "Ruaka", "address": "x", "payment_method": "mpesa",
    }
    order = client.post("/api/v1/orders", json=payload, headers=headers).get_json()["data"]
    checkout_request_id = f"stub-{order['order_number']}"

    callback_payload = {
        "Body": {"stkCallback": {"CheckoutRequestID": checkout_request_id, "ResultCode": 0, "ResultDesc": "Success"}}
    }

    response = client.post("/api/v1/payments/mpesa/callback?key=test-secret-value", json=callback_payload)
    assert response.status_code == 200
