from flask import Blueprint
from flask_jwt_extended import jwt_required

from app.api.auth import controller
from app.extensions import limiter

auth_bp = Blueprint("auth", __name__, url_prefix="/api/v1/auth")

auth_bp.route("/register", methods=["POST"])(limiter.limit("10 per hour")(controller.register))
auth_bp.route("/login", methods=["POST"])(limiter.limit("10 per minute")(controller.login))
auth_bp.route("/logout", methods=["POST"])(jwt_required()(controller.logout))
auth_bp.route("/refresh", methods=["POST"])(jwt_required(refresh=True)(controller.refresh))
auth_bp.route("/forgot-password", methods=["POST"])(limiter.limit("5 per hour")(controller.forgot_password))
auth_bp.route("/reset-password", methods=["POST"])(limiter.limit("10 per hour")(controller.reset_password))
