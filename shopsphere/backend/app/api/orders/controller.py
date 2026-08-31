from flask import request
from flask_jwt_extended import jwt_required, get_jwt_identity

from app.utils.response import success_response
from app.utils.exceptions import ValidationError
from app.utils.pagination import get_pagination_params, serialize_pagination
from app.utils.request_identity import resolve_cart_identity
from app.api.orders.schema import CheckoutSchema, UpdateOrderStatusSchema
from app.api.orders.service import OrderService

checkout_schema = CheckoutSchema()
update_status_schema = UpdateOrderStatusSchema()


def _admin_order_dict(order):
    """Admin-facing order payload, augmented with a one-click WhatsApp
    link addressed to the customer for the order's current status. Uses
    the safe_* variant so stores that haven't set a WhatsApp number yet
    just get `whatsapp_link: null` instead of a broken endpoint."""
    from app.api.whatsapp.service import WhatsAppService

    data = order.to_dict()
    data["whatsapp_link"] = WhatsAppService.safe_order_status_link(order)
    return data


def _admin_order_summary_dict(order):
    from app.api.whatsapp.service import WhatsAppService

    data = order.to_dict(include_items=False)
    data["whatsapp_link"] = WhatsAppService.safe_order_status_link(order)
    return data


def checkout():
    user_id, guest_token = resolve_cart_identity()
    data = checkout_schema.load(request.get_json(silent=True) or {})
    order = OrderService.checkout(user_id=user_id, guest_token=guest_token, data=data)

    from app.api.whatsapp.service import WhatsAppService

    response_data = order.to_dict()
    response_data["support_whatsapp_link"] = WhatsAppService.safe_support_link()
    return success_response(response_data, message="Order placed successfully.", status_code=201)


def track_order(order_number):
    phone = request.args.get("phone")
    if not phone:
        raise ValidationError("Phone number is required to track an order.")
    order = OrderService.track_order(order_number, phone)

    from app.api.whatsapp.service import WhatsAppService

    response_data = order.to_dict()
    response_data["assistance_whatsapp_link"] = WhatsAppService.safe_order_assistance_link(order)
    return success_response(response_data)


@jwt_required()
def my_orders():
    page, per_page = get_pagination_params()
    customer_id = get_jwt_identity()
    pagination = OrderService.list_for_customer(customer_id, page=page, per_page=per_page)
    return success_response(serialize_pagination(pagination, lambda o: o.to_dict(include_items=False)))


def admin_list_orders():
    page, per_page = get_pagination_params()
    filters = {
        "order_status": request.args.get("order_status"),
        "payment_status": request.args.get("payment_status"),
        "page": page,
        "per_page": per_page,
    }
    pagination = OrderService.list_admin(filters)
    return success_response(serialize_pagination(pagination, _admin_order_summary_dict))


def admin_get_order(order_id):
    order = OrderService.get_admin_by_id(order_id)
    return success_response(_admin_order_dict(order))


def update_order_status(order_id):
    data = update_status_schema.load(request.get_json(silent=True) or {})
    admin_id = get_jwt_identity()
    order = OrderService.update_status(
        order_id, order_status=data.get("order_status"), payment_status=data.get("payment_status"),
        admin_user_id=admin_id,
    )
    return success_response(_admin_order_dict(order), message="Order updated.")


def get_invoice(order_id):
    invoice = OrderService.get_invoice(order_id)
    return success_response(invoice)
