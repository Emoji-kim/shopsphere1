from flask import Blueprint

from app.api.reports import controller
from app.decorators.auth_decorators import admin_required

reports_bp = Blueprint("reports", __name__, url_prefix="/api/v1/admin/reports")

reports_bp.route("/sales", methods=["GET"])(admin_required(controller.sales_report))
reports_bp.route("/payment-methods", methods=["GET"])(admin_required(controller.payment_methods_report))
