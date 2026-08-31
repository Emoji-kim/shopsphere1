from flask import request
from flask_jwt_extended import get_jwt_identity

from app.utils.response import success_response
from app.utils.pagination import get_pagination_params, serialize_pagination
from app.api.customers.schema import UpdateCustomerStatusSchema
from app.api.customers.service import CustomerService

status_schema = UpdateCustomerStatusSchema()


def list_customers():
    page, per_page = get_pagination_params()
    search = request.args.get("search")
    pagination = CustomerService.list_customers(search=search, page=page, per_page=per_page)
    return success_response(serialize_pagination(pagination, lambda c: c.to_dict()))


def get_customer(customer_id):
    detail = CustomerService.get_detail(customer_id)
    return success_response(detail)


def update_customer_status(customer_id):
    data = status_schema.load(request.get_json(silent=True) or {})
    admin_id = get_jwt_identity()
    result = CustomerService.update_status(customer_id, data["is_active"], admin_id)
    return success_response(result, message="Customer status updated.")
