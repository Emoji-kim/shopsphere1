from flask import Blueprint
from flask_jwt_extended import jwt_required

from app.api.users import controller

users_bp = Blueprint("users", __name__, url_prefix="/api/v1/users")

users_bp.route("/me", methods=["GET"])(jwt_required()(controller.get_me))
users_bp.route("/me", methods=["PUT"])(jwt_required()(controller.update_me))
users_bp.route("/me/change-password", methods=["POST"])(jwt_required()(controller.change_password))
