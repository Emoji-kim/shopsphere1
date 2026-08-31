from flask import request
from flask_jwt_extended import get_jwt_identity

from app.utils.response import success_response
from app.utils.pagination import get_pagination_params, serialize_pagination
from app.api.payments.schema import RefundSchema
from app.api.payments.service import PaymentService

refund_schema = RefundSchema()


def admin_list_payments():
    page, per_page = get_pagination_params()
    filters = {"status": request.args.get("status"), "method": request.args.get("method"), "page": page, "per_page": per_page}
    pagination = PaymentService.list_admin(filters)
    return success_response(serialize_pagination(pagination, lambda p: p.to_dict()))


def list_payments_for_order(order_id):
    payments = PaymentService.list_for_order(order_id)
    return success_response([p.to_dict() for p in payments])


def mark_cod_paid(payment_id):
    admin_id = get_jwt_identity()
    payment = PaymentService.mark_cod_paid(payment_id, admin_id)
    return success_response(payment.to_dict(), message="Payment marked as paid.")


def refund_payment(payment_id):
    data = refund_schema.load(request.get_json(silent=True) or {})
    admin_id = get_jwt_identity()
    payment = PaymentService.refund(payment_id, admin_id, note=data.get("note"))
    return success_response(payment.to_dict(), message="Payment refunded.")


def verify_mpesa_status(checkout_request_id):
    result = PaymentService.verify_mpesa_status(checkout_request_id)
    return success_response(result, message="Status checked.")
