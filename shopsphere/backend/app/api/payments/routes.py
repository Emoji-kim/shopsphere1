from flask import Blueprint

from app.api.payments import controller
from app.decorators.auth_decorators import admin_required

payment_bp = Blueprint("payments", __name__, url_prefix="/api/v1/admin/payments")

payment_bp.route("", methods=["GET"])(admin_required(controller.admin_list_payments))
payment_bp.route("/order/<order_id>", methods=["GET"])(admin_required(controller.list_payments_for_order))
payment_bp.route("/<payment_id>/mark-paid", methods=["POST"])(admin_required(controller.mark_cod_paid))
payment_bp.route("/<payment_id>/refund", methods=["POST"])(admin_required(controller.refund_payment))
payment_bp.route("/mpesa/<checkout_request_id>/verify", methods=["POST"])(admin_required(controller.verify_mpesa_status))
