from flask import Blueprint

from app.api.cart import controller

cart_bp = Blueprint("cart", __name__, url_prefix="/api/v1/cart")

cart_bp.route("", methods=["GET"])(controller.get_cart)
cart_bp.route("/items", methods=["POST"])(controller.add_item)
cart_bp.route("/items/<item_id>", methods=["PUT"])(controller.update_item)
cart_bp.route("/items/<item_id>", methods=["DELETE"])(controller.remove_item)
cart_bp.route("", methods=["DELETE"])(controller.clear_cart)
cart_bp.route("/merge", methods=["POST"])(controller.merge_cart)
