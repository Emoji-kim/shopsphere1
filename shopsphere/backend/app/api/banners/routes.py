from flask import Blueprint

from app.api.banners import controller
from app.decorators.auth_decorators import admin_required

banner_bp = Blueprint("banners", __name__, url_prefix="/api/v1/banners")
admin_banner_bp = Blueprint("admin_banners", __name__, url_prefix="/api/v1/admin/banners")

banner_bp.route("", methods=["GET"])(controller.list_banners)

admin_banner_bp.route("", methods=["GET"])(admin_required(controller.admin_list_banners))
admin_banner_bp.route("", methods=["POST"])(admin_required(controller.create_banner))
admin_banner_bp.route("/reorder", methods=["PATCH"])(admin_required(controller.reorder_banners))
admin_banner_bp.route("/<banner_id>", methods=["PUT"])(admin_required(controller.update_banner))
admin_banner_bp.route("/<banner_id>", methods=["DELETE"])(admin_required(controller.delete_banner))
