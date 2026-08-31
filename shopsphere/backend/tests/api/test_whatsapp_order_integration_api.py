def _place_cod_order(client, product, token="wa-token-1"):
    headers = {"X-Guest-Cart-Token": token}
    client.post("/api/v1/cart/items", json={"product_id": product.id, "quantity": 1}, headers=headers)
    payload = {
        "customer_name": "Jane", "customer_phone": "0712345678", "county": "Kiambu",
        "town": "Ruaka", "address": "x", "payment_method": "cod",
    }
    return client.post("/api/v1/orders", json=payload, headers=headers).get_json()["data"]


def test_checkout_response_includes_support_link_when_configured(client, admin_headers, published_product):
    client.put("/api/v1/admin/settings", json={"whatsapp_number": "0712345678"}, headers=admin_headers)
    order = _place_cod_order(client, published_product, token="wa-token-2")
    assert order["support_whatsapp_link"] is not None
    assert order["support_whatsapp_link"].startswith("https://wa.me/254712345678")


def test_checkout_response_support_link_null_when_unconfigured(client, published_product):
    order = _place_cod_order(client, published_product, token="wa-token-3")
    assert order["support_whatsapp_link"] is None


def test_order_tracking_includes_assistance_link_when_configured(client, admin_headers, published_product):
    client.put("/api/v1/admin/settings", json={"whatsapp_number": "0712345678"}, headers=admin_headers)
    order = _place_cod_order(client, published_product, token="wa-token-4")

    response = client.get(f"/api/v1/orders/{order['order_number']}?phone=0712345678")
    assert response.get_json()["data"]["assistance_whatsapp_link"] is not None


def test_admin_order_detail_includes_status_specific_whatsapp_link(client, admin_headers, published_product):
    order = _place_cod_order(client, published_product, token="wa-token-5")

    # Update status to "confirmed" — should now carry a status-specific message.
    update_response = client.patch(
        f"/api/v1/admin/orders/{order['id']}/status", json={"order_status": "confirmed"}, headers=admin_headers
    )
    link = update_response.get_json()["data"]["whatsapp_link"]
    assert link is not None
    assert "254712345678" in link
    assert "confirmed" in link.lower() or "order" in link.lower()


def test_admin_order_list_includes_whatsapp_link_field(client, admin_headers, published_product):
    _place_cod_order(client, published_product, token="wa-token-6")
    response = client.get("/api/v1/admin/orders", headers=admin_headers)
    assert "whatsapp_link" in response.get_json()["data"]["items"][0]


def test_dedicated_order_assistance_endpoint_requires_matching_phone(client, admin_headers, published_product):
    client.put("/api/v1/admin/settings", json={"whatsapp_number": "0700000999"}, headers=admin_headers)
    order = _place_cod_order(client, published_product, token="wa-token-7")

    ok = client.get(f"/api/v1/whatsapp/order/{order['order_number']}/assistance?phone=0712345678")
    assert ok.status_code == 200
    assert "link" in ok.get_json()["data"]

    wrong = client.get(f"/api/v1/whatsapp/order/{order['order_number']}/assistance?phone=0700000000")
    assert wrong.status_code == 400


def test_product_share_link_frames_as_inquiry_when_business_number_set(client, admin_headers, published_product):
    client.put("/api/v1/admin/settings", json={"whatsapp_number": "0712345678"}, headers=admin_headers)
    response = client.get(f"/api/v1/whatsapp/product/{published_product.slug}")
    link = response.get_json()["data"]["link"]
    assert link.startswith("https://wa.me/254712345678")


def test_product_share_link_generic_when_no_business_number(client, published_product):
    response = client.get(f"/api/v1/whatsapp/product/{published_product.slug}")
    link = response.get_json()["data"]["link"]
    assert link.startswith("https://wa.me/?text=")
