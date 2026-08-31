from flask import Blueprint

from app.api.orders import controller
from app.decorators.auth_decorators import admin_required
from app.extensions import limiter

order_bp = Blueprint("orders", __name__, url_prefix="/api/v1/orders")
admin_order_bp = Blueprint("admin_orders", __name__, url_prefix="/api/v1/admin/orders")

# Checkout triggers a real M-Pesa STK push to the given phone number and
# reserves stock — unrated, this is an STK-push-spam and stock-lock abuse
# vector. Order tracking is a lookup gated only by order_number + phone;
# unrated, it's a brute-force target (see OrderService.track_order).
order_bp.route("", methods=["POST"])(limiter.limit("10 per minute")(controller.checkout))
order_bp.route("/my", methods=["GET"])(controller.my_orders)
order_bp.route("/<order_number>", methods=["GET"])(limiter.limit("15 per minute")(controller.track_order))

admin_order_bp.route("", methods=["GET"])(admin_required(controller.admin_list_orders))
admin_order_bp.route("/<order_id>", methods=["GET"])(admin_required(controller.admin_get_order))
admin_order_bp.route("/<order_id>/status", methods=["PATCH"])(admin_required(controller.update_order_status))
admin_order_bp.route("/<order_id>/invoice", methods=["GET"])(admin_required(controller.get_invoice))
