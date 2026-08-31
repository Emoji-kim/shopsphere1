from flask import Blueprint

from app.api.seo import controller

seo_bp = Blueprint("seo", __name__, url_prefix="/api/v1/seo")

seo_bp.route("/sitemap.xml", methods=["GET"])(controller.sitemap)
seo_bp.route("/robots.txt", methods=["GET"])(controller.robots_txt)
