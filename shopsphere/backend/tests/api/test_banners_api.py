def test_public_banners_only_show_active(client, admin_headers):
    client.post(
        "/api/v1/admin/banners",
        json={"title": "Sale!", "image_url": "https://example.com/a.jpg", "is_active": True},
        headers=admin_headers,
    )
    client.post(
        "/api/v1/admin/banners",
        json={"title": "Hidden", "image_url": "https://example.com/b.jpg", "is_active": False},
        headers=admin_headers,
    )

    response = client.get("/api/v1/banners")
    titles = [b["title"] for b in response.get_json()["data"]]
    assert titles == ["Sale!"]


def test_admin_list_banners_shows_all(client, admin_headers):
    client.post(
        "/api/v1/admin/banners",
        json={"title": "Hidden", "image_url": "https://example.com/b.jpg", "is_active": False},
        headers=admin_headers,
    )
    response = client.get("/api/v1/admin/banners", headers=admin_headers)
    assert len(response.get_json()["data"]) == 1


def test_create_banner_requires_title_and_image(client, admin_headers):
    response = client.post("/api/v1/admin/banners", json={"title": "No image"}, headers=admin_headers)
    assert response.status_code == 400


def test_banner_rejects_invalid_date_window(client, admin_headers):
    response = client.post(
        "/api/v1/admin/banners",
        json={
            "title": "Bad dates", "image_url": "https://example.com/a.jpg",
            "starts_at": "2026-08-01T00:00:00+00:00", "ends_at": "2026-07-01T00:00:00+00:00",
        },
        headers=admin_headers,
    )
    assert response.status_code == 400


def test_update_and_delete_banner(client, admin_headers):
    create_response = client.post(
        "/api/v1/admin/banners",
        json={"title": "Sale!", "image_url": "https://example.com/a.jpg"},
        headers=admin_headers,
    )
    banner_id = create_response.get_json()["data"]["id"]

    update_response = client.put(
        f"/api/v1/admin/banners/{banner_id}", json={"display_order": 2}, headers=admin_headers
    )
    assert update_response.get_json()["data"]["display_order"] == 2

    delete_response = client.delete(f"/api/v1/admin/banners/{banner_id}", headers=admin_headers)
    assert delete_response.status_code == 200


def test_reorder_banners(client, admin_headers):
    first = client.post(
        "/api/v1/admin/banners", json={"title": "A", "image_url": "https://example.com/a.jpg"}, headers=admin_headers
    ).get_json()["data"]
    second = client.post(
        "/api/v1/admin/banners", json={"title": "B", "image_url": "https://example.com/b.jpg"}, headers=admin_headers
    ).get_json()["data"]

    response = client.patch(
        "/api/v1/admin/banners/reorder",
        json={"items": [{"id": first["id"], "display_order": 2}, {"id": second["id"], "display_order": 1}]},
        headers=admin_headers,
    )
    assert response.status_code == 200
