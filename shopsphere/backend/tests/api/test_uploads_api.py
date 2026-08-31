import io


def _fake_image_file(name="test.jpg", content_type="image/jpeg", size_bytes=1024):
    return (io.BytesIO(b"0" * size_bytes), name)


def test_upload_image_requires_auth(client):
    response = client.post("/api/v1/admin/uploads/image", data={}, content_type="multipart/form-data")
    assert response.status_code == 401


def test_upload_image_stub_success(client, admin_headers):
    data = {"file": _fake_image_file()}
    response = client.post(
        "/api/v1/admin/uploads/image", data=data, headers=admin_headers, content_type="multipart/form-data"
    )
    assert response.status_code == 201
    body = response.get_json()["data"]
    assert "url" in body and "public_id" in body


def test_upload_image_rejects_missing_file(client, admin_headers):
    response = client.post(
        "/api/v1/admin/uploads/image", data={}, headers=admin_headers, content_type="multipart/form-data"
    )
    assert response.status_code == 400


def test_upload_image_rejects_oversized_file(client, admin_headers):
    data = {"file": _fake_image_file(size_bytes=6 * 1024 * 1024)}
    response = client.post(
        "/api/v1/admin/uploads/image", data=data, headers=admin_headers, content_type="multipart/form-data"
    )
    assert response.status_code == 400


def test_delete_image_requires_public_id(client, admin_headers):
    response = client.delete("/api/v1/admin/uploads/image", json={}, headers=admin_headers)
    assert response.status_code == 400


def test_delete_image_stub_success(client, admin_headers):
    response = client.delete(
        "/api/v1/admin/uploads/image", json={"public_id": "stub/abc123"}, headers=admin_headers
    )
    assert response.status_code == 200
