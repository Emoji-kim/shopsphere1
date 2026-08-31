from flask import Blueprint

from app.api.inventory import controller
from app.decorators.auth_decorators import admin_required

inventory_bp = Blueprint("inventory", __name__, url_prefix="/api/v1/admin/inventory")

inventory_bp.route("/low-stock", methods=["GET"])(admin_required(controller.list_low_stock))
inventory_bp.route("/out-of-stock", methods=["GET"])(admin_required(controller.list_out_of_stock))
inventory_bp.route("/logs/<product_id>", methods=["GET"])(admin_required(controller.list_logs_for_product))
inventory_bp.route("/adjust", methods=["POST"])(admin_required(controller.manual_adjust))
