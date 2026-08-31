def test_public_product_list_only_shows_published(client, published_product):
    response = client.get("/api/v1/products")
    assert response.status_code == 200
    body = response.get_json()["data"]
    assert body["pagination"]["total_items"] == 1
    assert body["items"][0]["slug"] == "samsung-galaxy-a56"


def test_public_product_detail_includes_attributes(client, published_product):
    response = client.get("/api/v1/products/samsung-galaxy-a56")
    assert response.status_code == 200
    body = response.get_json()["data"]
    assert body["attributes"]["ram_gb"] == 8


def test_admin_create_product_enforces_required_category_attribute(client, admin_headers, category):
    payload = {
        "name": "iPhone 15",
        "price": 120000,
        "sku": "IP15-BLU",
        "category_id": category.id,
        "attributes": {"color": "Blue"},  # missing required ram_gb
    }
    response = client.post("/api/v1/admin/products", json=payload, headers=admin_headers)
    assert response.status_code == 400


def test_admin_create_product_success(client, admin_headers, category):
    payload = {
        "name": "iPhone 15",
        "price": 120000,
        "sku": "IP15-BLU",
        "category_id": category.id,
        "attributes": {"ram_gb": 6, "color": "Blue"},
        "status": "published",
        "stock_quantity": 5,
    }
    response = client.post("/api/v1/admin/products", json=payload, headers=admin_headers)
    assert response.status_code == 201
    body = response.get_json()["data"]
    assert body["slug"] == "iphone-15"


def test_admin_create_product_rejects_discount_above_price(client, admin_headers, category):
    payload = {
        "name": "Bad Deal Phone",
        "price": 1000,
        "discount_price": 1200,
        "sku": "BAD-1",
        "category_id": category.id,
        "attributes": {"ram_gb": 4},
    }
    response = client.post("/api/v1/admin/products", json=payload, headers=admin_headers)
    assert response.status_code == 400


def test_category_filter_on_product_list(client, published_product, category):
    response = client.get(f"/api/v1/products?category={category.slug}")
    assert response.get_json()["data"]["pagination"]["total_items"] == 1

    response = client.get("/api/v1/products?category=nonexistent")
    assert response.get_json()["data"]["pagination"]["total_items"] == 0


def test_featured_and_latest_endpoints(client, admin_headers, category):
    client.post(
        "/api/v1/admin/products",
        json={
            "name": "Featured Phone", "price": 5000, "sku": "FEAT-1", "category_id": category.id,
            "attributes": {"ram_gb": 4}, "status": "published", "is_featured": True,
        },
        headers=admin_headers,
    )
    featured = client.get("/api/v1/products/featured")
    assert len(featured.get_json()["data"]) == 1

    latest = client.get("/api/v1/products/latest")
    assert len(latest.get_json()["data"]) == 1


def test_related_products_excludes_self(client, admin_headers, category, published_product):
    client.post(
        "/api/v1/admin/products",
        json={
            "name": "Other Phone", "price": 6000, "sku": "OTHER-1", "category_id": category.id,
            "attributes": {"ram_gb": 4}, "status": "published",
        },
        headers=admin_headers,
    )
    response = client.get(f"/api/v1/products/{published_product.slug}/related")
    slugs = [p["slug"] for p in response.get_json()["data"]]
    assert published_product.slug not in slugs
    assert "other-phone" in slugs


def test_admin_archive_and_publish_product(client, admin_headers, published_product):
    archive_response = client.post(
        f"/api/v1/admin/products/{published_product.id}/archive", headers=admin_headers
    )
    assert archive_response.get_json()["data"]["status"] == "archived"

    publish_response = client.post(
        f"/api/v1/admin/products/{published_product.id}/publish", headers=admin_headers
    )
    assert publish_response.get_json()["data"]["status"] == "published"


def test_admin_delete_product_soft_deletes(client, admin_headers, published_product):
    response = client.delete(f"/api/v1/admin/products/{published_product.id}", headers=admin_headers)
    assert response.status_code == 200

    # Soft-deleted products disappear from public listing.
    public_response = client.get("/api/v1/products")
    assert public_response.get_json()["data"]["pagination"]["total_items"] == 0
