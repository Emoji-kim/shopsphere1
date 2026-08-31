from flask import Blueprint

from app.api.products import controller
from app.decorators.auth_decorators import admin_required

product_bp = Blueprint("products", __name__, url_prefix="/api/v1/products")
admin_product_bp = Blueprint("admin_products", __name__, url_prefix="/api/v1/admin/products")

# Static-path routes registered before the dynamic <slug> route so
# "featured"/"latest" are never swallowed by the slug matcher — Werkzeug
# actually resolves static segments first regardless of order, but keeping
# them adjacent here is clearer for future readers.
product_bp.route("/featured", methods=["GET"])(controller.list_featured)
product_bp.route("/latest", methods=["GET"])(controller.list_latest)
product_bp.route("", methods=["GET"])(controller.list_products)
product_bp.route("/<slug>", methods=["GET"])(controller.get_product)
product_bp.route("/<slug>/related", methods=["GET"])(controller.list_related)

admin_product_bp.route("", methods=["GET"])(admin_required(controller.admin_list_products))
admin_product_bp.route("", methods=["POST"])(admin_required(controller.create_product))
admin_product_bp.route("/<product_id>", methods=["GET"])(admin_required(controller.admin_get_product))
admin_product_bp.route("/<product_id>", methods=["PUT"])(admin_required(controller.update_product))
admin_product_bp.route("/<product_id>", methods=["DELETE"])(admin_required(controller.delete_product))
admin_product_bp.route("/<product_id>/archive", methods=["POST"])(admin_required(controller.archive_product))
admin_product_bp.route("/<product_id>/publish", methods=["POST"])(admin_required(controller.publish_product))
