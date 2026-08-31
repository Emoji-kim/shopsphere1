from contextlib import contextmanager

from sqlalchemy import event

from app.extensions import db
from app.models.category import Category
from app.models.product import Product, ProductStatus
from app.models.product_image import ProductImage


@contextmanager
def count_queries():
    """Counts SQL statements executed against the test DB during the block."""
    counter = {"count": 0}

    def _on_execute(*args, **kwargs):
        counter["count"] += 1

    event.listen(db.engine, "before_cursor_execute", _on_execute)
    try:
        yield counter
    finally:
        event.remove(db.engine, "before_cursor_execute", _on_execute)


def _make_products_with_images(category, count=5):
    for i in range(count):
        product = Product(
            name=f"Product {i}",
            slug=f"product-{i}",
            price=1000 + i,
            sku=f"SKU-{i}",
            category_id=category.id,
            stock_quantity=10,
            status=ProductStatus.PUBLISHED,
        )
        db.session.add(product)
        db.session.flush()
        db.session.add(ProductImage(product_id=product.id, url=f"https://example.com/{i}.jpg", display_order=0))
    db.session.commit()


def test_product_list_does_not_n_plus_1_on_category_and_images(app, client, category):
    _make_products_with_images(category, count=5)

    with count_queries() as counter:
        response = client.get("/api/v1/products")
        assert response.status_code == 200
        assert response.get_json()["data"]["pagination"]["total_items"] == 5

    # Without eager loading this was ~1 (products) + 5 (categories) +
    # 5 (images) = 11+ queries (plus a COUNT query for pagination). With
    # joinedload/selectinload it should be a handful, not one per product.
    assert counter["count"] <= 6, f"Expected a handful of queries, got {counter['count']} — N+1 may have regressed."


def test_homepage_does_not_n_plus_1_across_featured_and_new_arrivals(app, client, category):
    _make_products_with_images(category, count=6)
    for product in Product.query.limit(3):
        product.is_featured = True
    db.session.commit()

    with count_queries() as counter:
        response = client.get("/api/v1/homepage")
        assert response.status_code == 200

    # Homepage combines banners + category tree + featured + new-arrivals —
    # several logical queries, but each product list should still be O(1)
    # queries, not O(n). This is the single highest-traffic endpoint, so
    # the regression guard here matters most.
    assert counter["count"] <= 12, f"Expected roughly a dozen queries, got {counter['count']} — N+1 may have regressed."
