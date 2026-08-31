from flask import request
from flask_jwt_extended import jwt_required, get_jwt_identity

from app.utils.response import success_response
from app.utils.request_identity import resolve_cart_identity, GUEST_TOKEN_HEADER
from app.api.cart.schema import AddCartItemSchema, UpdateCartItemSchema
from app.api.cart.service import CartService

add_item_schema = AddCartItemSchema()
update_item_schema = UpdateCartItemSchema()


def _with_guest_token(data: dict, guest_token: str):
    """Echoes the guest token back so a first-time visitor's frontend can
    start persisting it — a no-op for logged-in requests."""
    if guest_token:
        data["guest_token"] = guest_token
    return data


def get_cart():
    user_id, guest_token = resolve_cart_identity()
    cart, token = CartService.get_cart(user_id=user_id, guest_token=guest_token)
    return success_response(_with_guest_token(cart, token))


def add_item():
    user_id, guest_token = resolve_cart_identity()
    data = add_item_schema.load(request.get_json(silent=True) or {})
    cart, token = CartService.add_item(
        user_id=user_id, guest_token=guest_token, product_id=data["product_id"], quantity=data["quantity"]
    )
    return success_response(_with_guest_token(cart, token), message="Item added to cart.")


def update_item(item_id):
    user_id, guest_token = resolve_cart_identity()
    data = update_item_schema.load(request.get_json(silent=True) or {})
    cart = CartService.update_item_quantity(
        user_id=user_id, guest_token=guest_token, item_id=item_id, quantity=data["quantity"]
    )
    return success_response(cart, message="Cart updated.")


def remove_item(item_id):
    user_id, guest_token = resolve_cart_identity()
    cart = CartService.remove_item(user_id=user_id, guest_token=guest_token, item_id=item_id)
    return success_response(cart, message="Item removed.")


def clear_cart():
    user_id, guest_token = resolve_cart_identity()
    CartService.clear_cart(user_id=user_id, guest_token=guest_token)
    return success_response(message="Cart cleared.")


@jwt_required()
def merge_cart():
    user_id = get_jwt_identity()
    guest_token = request.headers.get(GUEST_TOKEN_HEADER)
    if not guest_token:
        return success_response(message="No guest cart to merge.")
    cart = CartService.merge_guest_into_user(user_id, guest_token)
    return success_response(cart, message="Guest cart merged.")
