def _add_to_cart(client, product, quantity=1, headers=None):
    headers = headers or {"X-Guest-Cart-Token": "checkout-test-token"}
    client.post("/api/v1/cart/items", json={"product_id": product.id, "quantity": quantity}, headers=headers)
    return headers


def _checkout_payload(payment_method="cod"):
    return {
        "customer_name": "Jane Wanjiru",
        "customer_phone": "0712345678",
        "customer_email": "jane@example.com",
        "county": "Kiambu",
        "town": "Ruaka",
        "address": "Behind the shopping center",
        "payment_method": payment_method,
    }


def test_checkout_fails_on_empty_cart(client):
    response = client.post(
        "/api/v1/orders", json=_checkout_payload(), headers={"X-Guest-Cart-Token": "empty-cart-token"}
    )
    assert response.status_code == 400


def test_cod_checkout_creates_order_and_decrements_stock(client, published_product):
    headers = _add_to_cart(client, published_product, quantity=2, headers={"X-Guest-Cart-Token": "co-token-1"})
    response = client.post("/api/v1/orders", json=_checkout_payload(), headers=headers)
    assert response.status_code == 201
    body = response.get_json()["data"]
    assert body["payment_method"] == "cod"
    assert body["order_status"] == "pending"
    assert body["total_amount"] == body["subtotal"] + body["delivery_fee"]

    from app.repositories.product_repository import ProductRepository

    refreshed = ProductRepository.get_by_id(published_product.id)
    assert refreshed.stock_quantity == 8  # started at 10, ordered 2


def test_checkout_clears_the_cart(client, published_product):
    headers = _add_to_cart(client, published_product, quantity=1, headers={"X-Guest-Cart-Token": "co-token-2"})
    client.post("/api/v1/orders", json=_checkout_payload(), headers=headers)

    cart_response = client.get("/api/v1/cart", headers=headers)
    assert cart_response.get_json()["data"]["items"] == []


def test_checkout_normalizes_phone_number(client, published_product):
    headers = _add_to_cart(client, published_product, headers={"X-Guest-Cart-Token": "co-token-3"})
    response = client.post("/api/v1/orders", json=_checkout_payload(), headers=headers)
    assert response.get_json()["data"]["customer_phone"] == "254712345678"


def test_checkout_rejects_insufficient_stock(client, published_product):
    headers = _add_to_cart(client, published_product, quantity=5, headers={"X-Guest-Cart-Token": "co-token-4"})

    # Reduce stock out from under the cart between add-to-cart and checkout.
    from app.repositories.product_repository import ProductRepository
    from app.extensions import db

    ProductRepository.update(published_product, stock_quantity=1)

    response = client.post("/api/v1/orders", json=_checkout_payload(), headers=headers)
    assert response.status_code == 409

    refreshed = ProductRepository.get_by_id(published_product.id)
    assert refreshed.stock_quantity == 1  # unchanged — rolled back


def test_mpesa_checkout_stub_still_creates_order(client, published_product):
    headers = _add_to_cart(client, published_product, headers={"X-Guest-Cart-Token": "co-token-5"})
    response = client.post("/api/v1/orders", json=_checkout_payload(payment_method="mpesa"), headers=headers)
    assert response.status_code == 201
    assert response.get_json()["data"]["payment_method"] == "mpesa"


def test_order_tracking_requires_matching_phone(client, published_product):
    headers = _add_to_cart(client, published_product, headers={"X-Guest-Cart-Token": "co-token-6"})
    checkout_response = client.post("/api/v1/orders", json=_checkout_payload(), headers=headers)
    order_number = checkout_response.get_json()["data"]["order_number"]

    ok = client.get(f"/api/v1/orders/{order_number}?phone=0712345678")
    assert ok.status_code == 200

    wrong = client.get(f"/api/v1/orders/{order_number}?phone=0700000000")
    assert wrong.status_code == 400


def test_logged_in_customer_sees_own_order_history(client, published_product, customer_headers):
    headers = dict(customer_headers)
    _add_to_cart(client, published_product, headers=headers)
    client.post("/api/v1/orders", json=_checkout_payload(), headers=headers)

    response = client.get("/api/v1/orders/my", headers=customer_headers)
    assert response.get_json()["data"]["pagination"]["total_items"] == 1


def test_admin_can_update_order_status_and_cancel_restocks(client, admin_headers, published_product):
    headers = _add_to_cart(client, published_product, quantity=3, headers={"X-Guest-Cart-Token": "co-token-7"})
    checkout_response = client.post("/api/v1/orders", json=_checkout_payload(), headers=headers)
    order_id = checkout_response.get_json()["data"]["id"]

    from app.repositories.product_repository import ProductRepository

    assert ProductRepository.get_by_id(published_product.id).stock_quantity == 7

    response = client.patch(
        f"/api/v1/admin/orders/{order_id}/status", json={"order_status": "cancelled"}, headers=admin_headers
    )
    assert response.status_code == 200
    assert response.get_json()["data"]["order_status"] == "cancelled"
    assert ProductRepository.get_by_id(published_product.id).stock_quantity == 10  # restocked


def test_admin_order_list_and_invoice(client, admin_headers, published_product):
    headers = _add_to_cart(client, published_product, headers={"X-Guest-Cart-Token": "co-token-8"})
    checkout_response = client.post("/api/v1/orders", json=_checkout_payload(), headers=headers)
    order_id = checkout_response.get_json()["data"]["id"]

    list_response = client.get("/api/v1/admin/orders", headers=admin_headers)
    assert list_response.get_json()["data"]["pagination"]["total_items"] == 1

    invoice_response = client.get(f"/api/v1/admin/orders/{order_id}/invoice", headers=admin_headers)
    assert invoice_response.status_code == 200
    assert "business" in invoice_response.get_json()["data"]
    assert "order" in invoice_response.get_json()["data"]
