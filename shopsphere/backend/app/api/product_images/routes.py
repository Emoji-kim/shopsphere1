from flask import Blueprint

from app.api.product_images import controller
from app.decorators.auth_decorators import admin_required

product_image_bp = Blueprint("product_images", __name__, url_prefix="/api/v1/admin/products/<product_id>/images")
admin_image_bp = Blueprint("admin_product_images", __name__, url_prefix="/api/v1/admin/product-images")

product_image_bp.route("", methods=["GET"])(admin_required(controller.list_images))
product_image_bp.route("", methods=["POST"])(admin_required(controller.add_image))
product_image_bp.route("/reorder", methods=["PATCH"])(admin_required(controller.reorder_images))

admin_image_bp.route("/<image_id>", methods=["DELETE"])(admin_required(controller.delete_image))
