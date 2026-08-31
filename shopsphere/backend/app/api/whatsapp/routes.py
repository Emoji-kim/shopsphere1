from flask import Blueprint

from app.api.whatsapp import controller

whatsapp_bp = Blueprint("whatsapp", __name__, url_prefix="/api/v1/whatsapp")

whatsapp_bp.route("/support", methods=["GET"])(controller.support_link)
whatsapp_bp.route("/product/<slug>", methods=["GET"])(controller.product_share_link)
whatsapp_bp.route("/order/<order_number>/assistance", methods=["GET"])(controller.order_assistance_link)
