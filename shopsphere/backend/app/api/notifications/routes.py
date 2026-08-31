from flask import Blueprint

from app.api.notifications import controller
from app.decorators.auth_decorators import admin_required

notification_bp = Blueprint("notifications", __name__, url_prefix="/api/v1/admin/notifications")

notification_bp.route("", methods=["GET"])(admin_required(controller.list_notifications))
notification_bp.route("/<notification_id>/read", methods=["PATCH"])(admin_required(controller.mark_read))
notification_bp.route("/mark-all-read", methods=["POST"])(admin_required(controller.mark_all_read))
