import io


def _fake_image_file(name="test.jpg"):
    return (io.BytesIO(b"0" * 1024), name)


def test_add_image_attaches_to_product_and_sets_main(client, admin_headers, published_product):
    response = client.post(
        f"/api/v1/admin/products/{published_product.id}/images",
        data={"file": _fake_image_file(), "is_main": "true", "alt_text": "Front view"},
        headers=admin_headers,
        content_type="multipart/form-data",
    )
    assert response.status_code == 201
    body = response.get_json()["data"]
    assert body["alt_text"] == "Front view"

    product_response = client.get(f"/api/v1/products/{published_product.slug}")
    assert product_response.get_json()["data"]["main_image_url"] == body["url"]


def test_list_images_for_product(client, admin_headers, published_product):
    client.post(
        f"/api/v1/admin/products/{published_product.id}/images",
        data={"file": _fake_image_file()},
        headers=admin_headers,
        content_type="multipart/form-data",
    )
    response = client.get(f"/api/v1/admin/products/{published_product.id}/images", headers=admin_headers)
    assert response.status_code == 200
    assert len(response.get_json()["data"]) == 1


def test_delete_image_clears_main_image_when_last_removed(client, admin_headers, published_product):
    add_response = client.post(
        f"/api/v1/admin/products/{published_product.id}/images",
        data={"file": _fake_image_file(), "is_main": "true"},
        headers=admin_headers,
        content_type="multipart/form-data",
    )
    image_id = add_response.get_json()["data"]["id"]

    delete_response = client.delete(f"/api/v1/admin/product-images/{image_id}", headers=admin_headers)
    assert delete_response.status_code == 200

    product_response = client.get(f"/api/v1/products/{published_product.slug}")
    assert product_response.get_json()["data"]["main_image_url"] is None


def test_reorder_images(client, admin_headers, published_product):
    first = client.post(
        f"/api/v1/admin/products/{published_product.id}/images",
        data={"file": _fake_image_file("a.jpg")},
        headers=admin_headers,
        content_type="multipart/form-data",
    ).get_json()["data"]
    second = client.post(
        f"/api/v1/admin/products/{published_product.id}/images",
        data={"file": _fake_image_file("b.jpg")},
        headers=admin_headers,
        content_type="multipart/form-data",
    ).get_json()["data"]

    response = client.patch(
        f"/api/v1/admin/products/{published_product.id}/images/reorder",
        json={"items": [{"id": first["id"], "display_order": 2}, {"id": second["id"], "display_order": 1}]},
        headers=admin_headers,
    )
    assert response.status_code == 200
