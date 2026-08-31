from flask import Blueprint

from app.api.settings import controller
from app.decorators.auth_decorators import admin_required

settings_bp = Blueprint("settings", __name__, url_prefix="/api/v1/settings")
admin_settings_bp = Blueprint("admin_settings", __name__, url_prefix="/api/v1/admin/settings")

settings_bp.route("", methods=["GET"])(controller.get_public_settings)

admin_settings_bp.route("", methods=["GET"])(admin_required(controller.get_admin_settings))
admin_settings_bp.route("", methods=["PUT"])(admin_required(controller.update_settings))
