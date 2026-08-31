from flask import Blueprint

from app.api.dashboard import controller
from app.decorators.auth_decorators import admin_required

dashboard_bp = Blueprint("dashboard", __name__, url_prefix="/api/v1/admin/dashboard")

dashboard_bp.route("", methods=["GET"])(admin_required(controller.get_overview))
