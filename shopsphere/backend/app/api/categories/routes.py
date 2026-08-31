from flask import Blueprint

from app.api.categories import controller
from app.decorators.auth_decorators import admin_required

category_bp = Blueprint("categories", __name__, url_prefix="/api/v1/categories")
admin_category_bp = Blueprint("admin_categories", __name__, url_prefix="/api/v1/admin/categories")

category_bp.route("", methods=["GET"])(controller.list_categories)
category_bp.route("/<slug>", methods=["GET"])(controller.get_category)

admin_category_bp.route("", methods=["GET"])(admin_required(controller.admin_list_categories))
admin_category_bp.route("", methods=["POST"])(admin_required(controller.create_category))
admin_category_bp.route("/reorder", methods=["PATCH"])(admin_required(controller.reorder_categories))
admin_category_bp.route("/<category_id>", methods=["PUT"])(admin_required(controller.update_category))
admin_category_bp.route("/<category_id>", methods=["DELETE"])(admin_required(controller.delete_category))
