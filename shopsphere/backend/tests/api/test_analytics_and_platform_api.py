def test_analytics_config_default_disabled(client):
    response = client.get("/api/v1/analytics/config")
    assert response.status_code == 200
    body = response.get_json()["data"]
    assert body["ga_enabled"] is False
    assert body["ga_measurement_id"] is None


def test_security_headers_present_on_every_response(client):
    response = client.get("/api/v1/health")
    assert response.headers.get("X-Content-Type-Options") == "nosniff"
    assert response.headers.get("X-Frame-Options") == "DENY"
    assert response.headers.get("Referrer-Policy") == "strict-origin-when-cross-origin"
    assert "Permissions-Policy" in response.headers


def test_security_headers_present_on_error_responses_too(client):
    response = client.get("/api/v1/nonexistent-route")
    assert response.status_code == 404
    assert response.headers.get("X-Content-Type-Options") == "nosniff"


def test_health_check(client):
    response = client.get("/api/v1/health")
    assert response.status_code == 200
    assert response.get_json()["data"]["status"] == "healthy"
