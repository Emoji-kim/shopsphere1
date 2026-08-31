from flask import Blueprint

from app.api.mpesa import controller

mpesa_bp = Blueprint("mpesa", __name__, url_prefix="/api/v1/payments/mpesa")

mpesa_bp.route("/callback", methods=["POST"])(controller.mpesa_callback)
