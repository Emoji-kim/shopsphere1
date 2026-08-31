def test_category_tree_cache_invalidates_on_create(client, admin_headers):
    first = client.get("/api/v1/categories")
    initial_count = len(first.get_json()["data"])

    client.post("/api/v1/admin/categories", json={"name": "Brand New Category"}, headers=admin_headers)

    second = client.get("/api/v1/categories")
    assert len(second.get_json()["data"]) == initial_count + 1
    assert any(c["name"] == "Brand New Category" for c in second.get_json()["data"])


def test_category_tree_cache_invalidates_on_update(client, admin_headers, category):
    client.get("/api/v1/categories")  # warm the cache

    client.put(f"/api/v1/admin/categories/{category.id}", json={"name": "Renamed Category"}, headers=admin_headers)

    response = client.get("/api/v1/categories")
    names = [c["name"] for c in response.get_json()["data"]]
    assert "Renamed Category" in names


def test_homepage_cache_invalidates_on_banner_create(client, admin_headers):
    first = client.get("/api/v1/homepage")
    assert first.get_json()["data"]["banners"] == []

    client.post(
        "/api/v1/admin/banners", json={"title": "Big Sale", "image_url": "https://example.com/a.jpg"}, headers=admin_headers
    )

    second = client.get("/api/v1/homepage")
    assert len(second.get_json()["data"]["banners"]) == 1
    assert second.get_json()["data"]["banners"][0]["title"] == "Big Sale"


def test_homepage_cache_invalidates_on_product_publish(client, admin_headers, published_product):
    # published_product fixture creates it directly in the DB, bypassing
    # the service layer (and therefore the cache) — archive then re-publish
    # through the API to exercise the actual invalidation path.
    client.post(f"/api/v1/admin/products/{published_product.id}/archive", headers=admin_headers)
    client.get("/api/v1/homepage")  # warm the cache on the now-archived state

    client.post(f"/api/v1/admin/products/{published_product.id}/publish", headers=admin_headers)

    response = client.get("/api/v1/homepage")
    slugs = [p["slug"] for p in response.get_json()["data"]["new_arrivals"]]
    assert published_product.slug in slugs


def test_public_settings_cache_invalidates_on_update(client, admin_headers):
    first = client.get("/api/v1/settings")
    assert first.get_json()["data"]["business_name"] == "ShopSphere"

    client.put("/api/v1/admin/settings", json={"business_name": "Brian's Store"}, headers=admin_headers)

    second = client.get("/api/v1/settings")
    assert second.get_json()["data"]["business_name"] == "Brian's Store"


def test_category_cache_is_genuinely_a_cache_not_just_working_by_coincidence(app, client, category):
    """
    The invalidation tests above prove that going through the service layer
    keeps the cache correct — but that alone doesn't prove caching is
    actually happening (the tests would pass identically if @cache.cached
    were silently a no-op). This proves a real cache hit: changing the
    category directly in the DB, bypassing CategoryService entirely (so no
    invalidation fires), and confirming the API still returns the stale
    cached value rather than the fresh DB state.
    """
    from app.extensions import db

    client.get("/api/v1/categories")  # populate the cache

    category.name = "Changed Directly In DB, Bypassing The Cache"
    db.session.commit()

    response = client.get("/api/v1/categories")
    names = [c["name"] for c in response.get_json()["data"]]
    assert "Changed Directly In DB, Bypassing The Cache" not in names, (
        "Expected the stale cached response — if this fails, caching isn't actually active."
    )
