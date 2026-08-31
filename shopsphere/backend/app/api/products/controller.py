from flask import request

from app.utils.response import success_response
from app.utils.pagination import get_pagination_params, serialize_pagination
from app.api.products.schema import ProductWriteSchema
from app.api.products.service import ProductService

product_write_schema = ProductWriteSchema()


def list_products():
    page, per_page = get_pagination_params()
    filters = {
        "category": request.args.get("category"),
        "search": request.args.get("search"),
        "brand": request.args.get("brand"),
        "min_price": request.args.get("min_price", type=float),
        "max_price": request.args.get("max_price", type=float),
        "sort": request.args.get("sort", "newest"),
        "page": page,
        "per_page": per_page,
    }
    pagination = ProductService.list_public(filters)
    return success_response(serialize_pagination(pagination, lambda p: p.to_dict()))


def get_product(slug):
    product = ProductService.get_public_by_slug(slug)
    return success_response(product.to_dict(detailed=True))


def list_featured():
    limit = request.args.get("limit", 12, type=int)
    products = ProductService.list_featured(limit=limit)
    return success_response([p.to_dict() for p in products])


def list_latest():
    limit = request.args.get("limit", 12, type=int)
    products = ProductService.list_latest(limit=limit)
    return success_response([p.to_dict() for p in products])


def list_related(slug):
    limit = request.args.get("limit", 8, type=int)
    products = ProductService.list_related(slug, limit=limit)
    return success_response([p.to_dict() for p in products])


def admin_list_products():
    page, per_page = get_pagination_params()
    filters = {
        "status": request.args.get("status"),
        "category_id": request.args.get("category_id"),
        "page": page,
        "per_page": per_page,
    }
    pagination = ProductService.list_admin(filters)
    return success_response(serialize_pagination(pagination, lambda p: p.to_dict(detailed=True)))


def admin_get_product(product_id):
    product = ProductService.get_admin_by_id(product_id)
    return success_response(product.to_dict(detailed=True))


def create_product():
    data = product_write_schema.load(request.get_json(silent=True) or {})
    product = ProductService.create(data)
    return success_response(product.to_dict(detailed=True), message="Product created.", status_code=201)


def update_product(product_id):
    data = product_write_schema.load(request.get_json(silent=True) or {}, partial=True)
    product = ProductService.update(product_id, data)
    return success_response(product.to_dict(detailed=True), message="Product updated.")


def delete_product(product_id):
    ProductService.delete(product_id)
    return success_response(message="Product deleted.")


def archive_product(product_id):
    product = ProductService.archive(product_id)
    return success_response(product.to_dict(detailed=True), message="Product archived.")


def publish_product(product_id):
    product = ProductService.publish(product_id)
    return success_response(product.to_dict(detailed=True), message="Product published.")
