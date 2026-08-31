def test_public_category_tree(client, category):
    response = client.get("/api/v1/categories")
    assert response.status_code == 200
    body = response.get_json()["data"]
    assert body[0]["slug"] == "phones"


def test_get_category_by_slug(client, category):
    response = client.get("/api/v1/categories/phones")
    assert response.status_code == 200
    assert response.get_json()["data"]["attribute_schema"][0]["key"] == "ram_gb"


def test_get_category_404(client):
    response = client.get("/api/v1/categories/nonexistent")
    assert response.status_code == 404
    assert response.get_json()["success"] is False


def test_admin_create_category(client, admin_headers):
    response = client.post(
        "/api/v1/admin/categories",
        json={"name": "Fashion", "attribute_schema": [{"key": "size", "label": "Size", "type": "string"}]},
        headers=admin_headers,
    )
    assert response.status_code == 201
    assert response.get_json()["data"]["slug"] == "fashion"


def test_admin_create_category_requires_auth(client):
    response = client.post("/api/v1/admin/categories", json={"name": "Fashion"})
    assert response.status_code == 401


def test_admin_create_category_rejects_duplicate_attribute_keys(client, admin_headers):
    response = client.post(
        "/api/v1/admin/categories",
        json={
            "name": "Beauty",
            "attribute_schema": [
                {"key": "volume", "label": "Volume", "type": "string"},
                {"key": "volume", "label": "Volume again", "type": "string"},
            ],
        },
        headers=admin_headers,
    )
    assert response.status_code == 400


def test_admin_update_category(client, admin_headers, category):
    response = client.put(
        f"/api/v1/admin/categories/{category.id}", json={"display_order": 5}, headers=admin_headers
    )
    assert response.status_code == 200
    assert response.get_json()["data"]["display_order"] == 5


def test_admin_delete_category_blocked_when_products_exist(client, admin_headers, category, published_product):
    response = client.delete(f"/api/v1/admin/categories/{category.id}", headers=admin_headers)
    assert response.status_code == 400


def test_admin_reorder_categories(client, admin_headers, category):
    response = client.patch(
        "/api/v1/admin/categories/reorder",
        json={"items": [{"id": category.id, "display_order": 3}]},
        headers=admin_headers,
    )
    assert response.status_code == 200
