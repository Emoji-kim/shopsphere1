from flask import Blueprint

from app.api.homepage import controller

homepage_bp = Blueprint("homepage", __name__, url_prefix="/api/v1/homepage")

homepage_bp.route("", methods=["GET"])(controller.get_homepage)
