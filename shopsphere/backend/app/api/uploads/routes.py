from flask import Blueprint

from app.api.uploads import controller
from app.decorators.auth_decorators import admin_required

upload_bp = Blueprint("uploads", __name__, url_prefix="/api/v1/admin/uploads")

upload_bp.route("/image", methods=["POST"])(admin_required(controller.upload_image))
upload_bp.route("/image", methods=["DELETE"])(admin_required(controller.delete_image))
