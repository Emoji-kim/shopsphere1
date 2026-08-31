from flask import request
from flask_jwt_extended import verify_jwt_in_request, get_jwt_identity

GUEST_TOKEN_HEADER = "X-Guest-Cart-Token"


def resolve_cart_identity():
    """
    Returns (user_id, guest_token). JWT is optional here — cart access
    works for both logged-in customers and anonymous guests. If a valid
    JWT is present, user_id wins and guest_token is ignored for lookup
    (see CartRepository.get_or_create).
    """
    verify_jwt_in_request(optional=True)
    user_id = get_jwt_identity()
    guest_token = request.headers.get(GUEST_TOKEN_HEADER) or request.args.get("guest_token")
    return user_id, guest_token
