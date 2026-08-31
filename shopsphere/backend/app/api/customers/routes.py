from flask import Blueprint

from app.api.customers import controller
from app.decorators.auth_decorators import admin_required

customer_bp = Blueprint("customers", __name__, url_prefix="/api/v1/admin/customers")

customer_bp.route("", methods=["GET"])(admin_required(controller.list_customers))
customer_bp.route("/<customer_id>", methods=["GET"])(admin_required(controller.get_customer))
customer_bp.route("/<customer_id>/status", methods=["PATCH"])(admin_required(controller.update_customer_status))
