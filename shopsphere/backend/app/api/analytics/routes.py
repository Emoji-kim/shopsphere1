from flask import Blueprint

from app.api.analytics import controller

analytics_bp = Blueprint("analytics", __name__, url_prefix="/api/v1/analytics")

analytics_bp.route("/config", methods=["GET"])(controller.get_config)
