def test_low_stock_endpoint(client, admin_headers, category):
    from app.models.product import Product, ProductStatus
    from app.extensions import db

    low_stock_product = Product(
        name="Almost Gone", slug="almost-gone", price=1000, sku="LOW-1",
        category_id=category.id, stock_quantity=2, low_stock_threshold=5, status=ProductStatus.PUBLISHED,
    )
    db.session.add(low_stock_product)
    db.session.commit()

    response = client.get("/api/v1/admin/inventory/low-stock", headers=admin_headers)
    assert response.status_code == 200
    slugs = [p["slug"] for p in response.get_json()["data"]]
    assert "almost-gone" in slugs


def test_out_of_stock_endpoint(client, admin_headers, category):
    from app.models.product import Product, ProductStatus
    from app.extensions import db

    out_of_stock_product = Product(
        name="All Gone", slug="all-gone", price=1000, sku="OOS-1",
        category_id=category.id, stock_quantity=0, status=ProductStatus.PUBLISHED,
    )
    db.session.add(out_of_stock_product)
    db.session.commit()

    response = client.get("/api/v1/admin/inventory/out-of-stock", headers=admin_headers)
    slugs = [p["slug"] for p in response.get_json()["data"]]
    assert "all-gone" in slugs


def test_manual_stock_adjustment_increase(client, admin_headers, published_product):
    response = client.post(
        "/api/v1/admin/inventory/adjust",
        json={"product_id": published_product.id, "quantity_change": 5, "note": "Restocked from supplier"},
        headers=admin_headers,
    )
    assert response.status_code == 201
    assert response.get_json()["data"]["stock_after"] == 15  # started at 10


def test_manual_stock_adjustment_rejects_going_negative(client, admin_headers, published_product):
    response = client.post(
        "/api/v1/admin/inventory/adjust",
        json={"product_id": published_product.id, "quantity_change": -999, "note": "Oops"},
        headers=admin_headers,
    )
    assert response.status_code == 400


def test_inventory_logs_for_product(client, admin_headers, published_product):
    client.post(
        "/api/v1/admin/inventory/adjust",
        json={"product_id": published_product.id, "quantity_change": 3, "note": "Adjustment"},
        headers=admin_headers,
    )
    response = client.get(f"/api/v1/admin/inventory/logs/{published_product.id}", headers=admin_headers)
    assert response.status_code == 200
    assert response.get_json()["data"]["pagination"]["total_items"] == 1
