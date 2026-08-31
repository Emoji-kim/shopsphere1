from flask import request
from flask_jwt_extended import get_jwt_identity

from app.utils.response import success_response
from app.utils.pagination import get_pagination_params, serialize_pagination
from app.api.inventory.schema import ManualAdjustmentSchema
from app.api.inventory.service import InventoryService

adjustment_schema = ManualAdjustmentSchema()


def list_low_stock():
    products = InventoryService.list_low_stock()
    return success_response([p.to_dict() for p in products])


def list_out_of_stock():
    products = InventoryService.list_out_of_stock()
    return success_response([p.to_dict() for p in products])


def list_logs_for_product(product_id):
    page, per_page = get_pagination_params()
    pagination = InventoryService.list_for_product(product_id, page=page, per_page=per_page)
    return success_response(serialize_pagination(pagination, lambda log: log.to_dict()))


def manual_adjust():
    data = adjustment_schema.load(request.get_json(silent=True) or {})
    admin_id = get_jwt_identity()
    log_entry = InventoryService.manual_adjust(
        data["product_id"], data["quantity_change"], data.get("note"), admin_id
    )
    return success_response(log_entry.to_dict(), message="Stock adjusted.", status_code=201)
