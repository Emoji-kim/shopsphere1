from app.extensions import db
from app.models.cart import Cart, CartItem
from app.models.mixins import generate_uuid
from app.repositories.base import BaseRepository


class CartRepository(BaseRepository):
    model = Cart

    @classmethod
    def get_by_user(cls, user_id: str):
        return Cart.query.filter_by(user_id=user_id).first()

    @classmethod
    def get_by_guest_token(cls, guest_token: str):
        return Cart.query.filter_by(guest_token=guest_token).first()

    @classmethod
    def get_or_create(cls, user_id: str = None, guest_token: str = None):
        """
        Returns (cart, guest_token). If user_id is given, guest_token is
        ignored for lookup (a logged-in customer always has exactly one
        cart tied to their account — merging a guest cart into it is a
        separate explicit step, see CartService.merge_guest_into_user).
        If neither identifies an existing cart, a fresh guest cart is
        created and its token returned so the caller can hand it back to
        the frontend to persist.
        """
        if user_id:
            cart = cls.get_by_user(user_id)
            if not cart:
                cart = Cart(user_id=user_id)
                db.session.add(cart)
                db.session.commit()
            return cart, None

        token = guest_token or generate_uuid()
        cart = cls.get_by_guest_token(token)
        if not cart:
            cart = Cart(guest_token=token)
            db.session.add(cart)
            db.session.commit()
        return cart, token


class CartItemRepository(BaseRepository):
    model = CartItem

    @classmethod
    def get_item(cls, cart_id: str, product_id: str):
        return CartItem.query.filter_by(cart_id=cart_id, product_id=product_id).first()
