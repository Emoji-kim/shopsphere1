import pytest

from app import create_app
from app.extensions import db as _db
from app.models.user import User, UserRole
from app.models.category import Category
from app.models.product import Product, ProductStatus


@pytest.fixture()
def app():
    application = create_app("testing")
    with application.app_context():
        _db.create_all()
        yield application
        _db.session.remove()
        _db.drop_all()


@pytest.fixture()
def client(app):
    return app.test_client()


@pytest.fixture()
def admin_user(app):
    user = User(name="Brian", email="admin@shopsphere.test", role=UserRole.ADMIN, email_verified=True)
    user.set_password("SuperSecret123")
    _db.session.add(user)
    _db.session.commit()
    return user


@pytest.fixture()
def admin_tokens(client, admin_user):
    response = client.post(
        "/api/v1/auth/login",
        json={"email": "admin@shopsphere.test", "password": "SuperSecret123"},
    )
    assert response.status_code == 200
    return response.get_json()["data"]


@pytest.fixture()
def admin_headers(admin_tokens):
    return {"Authorization": f"Bearer {admin_tokens['access_token']}"}


@pytest.fixture()
def category(app):
    cat = Category(
        name="Phones",
        slug="phones",
        attribute_schema=[
            {"key": "ram_gb", "label": "RAM (GB)", "type": "number", "required": True},
            {"key": "color", "label": "Color", "type": "string", "required": False},
        ],
    )
    _db.session.add(cat)
    _db.session.commit()
    return cat


@pytest.fixture()
def published_product(app, category):
    product = Product(
        name="Samsung Galaxy A56",
        slug="samsung-galaxy-a56",
        price=42999,
        sku="SGA56-BLK",
        category_id=category.id,
        stock_quantity=10,
        status=ProductStatus.PUBLISHED,
        attributes={"ram_gb": 8, "color": "Black"},
    )
    _db.session.add(product)
    _db.session.commit()
    return product


@pytest.fixture()
def customer_user(app):
    user = User(name="Jane Wanjiru", email="jane.customer@example.com", phone="254700000111", role=UserRole.CUSTOMER)
    user.set_password("CustomerPass123")
    _db.session.add(user)
    _db.session.commit()
    return user


@pytest.fixture()
def customer_headers(client, customer_user):
    response = client.post(
        "/api/v1/auth/login", json={"email": "jane.customer@example.com", "password": "CustomerPass123"}
    )
    token = response.get_json()["data"]["access_token"]
    return {"Authorization": f"Bearer {token}"}
