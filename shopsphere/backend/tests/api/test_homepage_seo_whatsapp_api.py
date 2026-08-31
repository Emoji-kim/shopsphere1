def test_homepage_aggregates_everything(client, admin_headers, category, published_product):
    client.post(
        "/api/v1/admin/banners",
        json={"title": "Sale!", "image_url": "https://example.com/a.jpg"},
        headers=admin_headers,
    )
    client.put("/api/v1/admin/products/" + published_product.id, json={"is_featured": True}, headers=admin_headers)

    response = client.get("/api/v1/homepage")
    assert response.status_code == 200
    body = response.get_json()["data"]
    assert body["business"]["business_name"] == "ShopSphere"
    assert len(body["banners"]) == 1
    assert body["categories"][0]["slug"] == category.slug
    assert len(body["featured_products"]) == 1
    assert len(body["new_arrivals"]) == 1


def test_sitemap_returns_xml(client, published_product, category):
    response = client.get("/api/v1/seo/sitemap.xml")
    assert response.status_code == 200
    assert response.mimetype == "application/xml"
    body = response.get_data(as_text=True)
    assert "<urlset" in body
    assert published_product.slug in body
    assert category.slug in body


def test_robots_txt_returns_plain_text(client):
    response = client.get("/api/v1/seo/robots.txt")
    assert response.status_code == 200
    assert response.mimetype == "text/plain"
    assert "Sitemap:" in response.get_data(as_text=True)


def test_whatsapp_support_link_requires_configured_number(client):
    response = client.get("/api/v1/whatsapp/support")
    assert response.status_code == 400  # no whatsapp_number set on default settings


def test_whatsapp_support_link_once_configured(client, admin_headers):
    client.put("/api/v1/admin/settings", json={"whatsapp_number": "0712345678"}, headers=admin_headers)
    response = client.get("/api/v1/whatsapp/support")
    assert response.status_code == 200
    assert response.get_json()["data"]["link"].startswith("https://wa.me/254712345678")


def test_whatsapp_product_share_link(client, published_product):
    response = client.get(f"/api/v1/whatsapp/product/{published_product.slug}")
    assert response.status_code == 200
    assert "wa.me" in response.get_json()["data"]["link"]


def test_whatsapp_product_share_404(client):
    response = client.get("/api/v1/whatsapp/product/nonexistent")
    assert response.status_code == 404
