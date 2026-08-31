from flask import request

from app.extensions import cache
from app.utils.response import success_response
from app.utils.cache_keys import CATEGORY_TREE_CACHE_KEY
from app.api.categories.schema import CategoryWriteSchema, ReorderCategoriesSchema
from app.api.categories.service import CategoryService

category_write_schema = CategoryWriteSchema()
reorder_schema = ReorderCategoriesSchema()


@cache.cached(timeout=300, key_prefix=CATEGORY_TREE_CACHE_KEY)
def list_categories():
    return success_response(CategoryService.get_tree())


def get_category(slug):
    category = CategoryService.get_by_slug(slug)
    return success_response(category.to_dict())


def admin_list_categories():
    categories = CategoryService.list_all_admin()
    return success_response([c.to_dict() for c in categories])


def create_category():
    data = category_write_schema.load(request.get_json(silent=True) or {})
    category = CategoryService.create(data)
    return success_response(category.to_dict(), message="Category created.", status_code=201)


def update_category(category_id):
    data = category_write_schema.load(request.get_json(silent=True) or {}, partial=True)
    category = CategoryService.update(category_id, data)
    return success_response(category.to_dict(), message="Category updated.")


def delete_category(category_id):
    CategoryService.delete(category_id)
    return success_response(message="Category deleted.")


def reorder_categories():
    data = reorder_schema.load(request.get_json(silent=True) or {})
    CategoryService.reorder(data["items"])
    return success_response(message="Categories reordered.")
