from app.extensions import db
from app.utils.exceptions import NotFoundError
from app.models.cart import Cart
from app.api.cart.repository import CartRepository, CartItemRepository
from app.api.cart.validators import validate_requested_quantity_available
from app.repositories.product_repository import ProductRepository


def _with_delivery_estimate(cart_dict: dict) -> dict:
    """
    Adds an estimated delivery fee + grand total to the cart response.
    Public settings deliberately don't expose default_delivery_fee (see
    SettingsService.get_public — it's treated as an operational figure,
    not storefront content) but hiding it from the cart specifically meant
    customers didn't know their delivery cost until after placing the
    order, which is a real checkout-abandonment risk. Showing it here,
    scoped to "you're actively shopping," is a narrower exposure than
    adding it to the general public settings response.
    """
    from app.seed import get_or_create_business_settings

    delivery_fee = float(get_or_create_business_settings().default_delivery_fee)
    cart_dict["estimated_delivery_fee"] = delivery_fee
    cart_dict["estimated_total"] = cart_dict["subtotal"] + delivery_fee
    return cart_dict


class CartService:
    @staticmethod
    def get_cart(user_id: str = None, guest_token: str = None) -> tuple:
        """Returns (cart_dict, guest_token_to_persist)."""
        cart, token = CartRepository.get_or_create(user_id=user_id, guest_token=guest_token)
        return _with_delivery_estimate(cart.to_dict()), token

    @staticmethod
    def add_item(user_id: str = None, guest_token: str = None, product_id: str = None, quantity: int = 1) -> tuple:
        cart, token = CartRepository.get_or_create(user_id=user_id, guest_token=guest_token)

        product = ProductRepository.get_by_id(product_id)
        existing_item = CartItemRepository.get_item(cart.id, product_id)
        combined_quantity = quantity + (existing_item.quantity if existing_item else 0)
        validate_requested_quantity_available(product, combined_quantity)

        if existing_item:
            CartItemRepository.update(existing_item, quantity=combined_quantity)
        else:
            from app.models.cart import CartItem

            item = CartItem(cart_id=cart.id, product_id=product_id, quantity=quantity)
            CartItemRepository.create(item)

        db.session.refresh(cart)
        return _with_delivery_estimate(cart.to_dict()), token

    @staticmethod
    def update_item_quantity(user_id: str = None, guest_token: str = None, item_id: str = None, quantity: int = 1):
        cart, _ = CartRepository.get_or_create(user_id=user_id, guest_token=guest_token)
        item = CartItemRepository.get_by_id(item_id)
        if not item or item.cart_id != cart.id:
            raise NotFoundError("Cart item not found.")

        product = ProductRepository.get_by_id(item.product_id)
        validate_requested_quantity_available(product, quantity)

        CartItemRepository.update(item, quantity=quantity)
        db.session.refresh(cart)
        return _with_delivery_estimate(cart.to_dict())

    @staticmethod
    def remove_item(user_id: str = None, guest_token: str = None, item_id: str = None):
        cart, _ = CartRepository.get_or_create(user_id=user_id, guest_token=guest_token)
        item = CartItemRepository.get_by_id(item_id)
        if not item or item.cart_id != cart.id:
            raise NotFoundError("Cart item not found.")

        CartItemRepository.delete(item)
        db.session.refresh(cart)
        return _with_delivery_estimate(cart.to_dict())

    @staticmethod
    def clear_cart(user_id: str = None, guest_token: str = None):
        cart, _ = CartRepository.get_or_create(user_id=user_id, guest_token=guest_token)
        for item in list(cart.items):
            CartItemRepository.delete(item)

    @staticmethod
    def merge_guest_into_user(user_id: str, guest_token: str) -> dict:
        """Called right after login when the frontend still holds a guest
        cart token — folds guest cart items into the user's persistent
        cart, summing quantities on overlapping products, then discards the
        guest cart."""
        guest_cart = CartRepository.get_by_guest_token(guest_token)
        user_cart, _ = CartRepository.get_or_create(user_id=user_id)

        if guest_cart and guest_cart.id != user_cart.id:
            for guest_item in list(guest_cart.items):
                existing = CartItemRepository.get_item(user_cart.id, guest_item.product_id)
                if existing:
                    CartItemRepository.update(existing, quantity=existing.quantity + guest_item.quantity)
                else:
                    from app.models.cart import CartItem

                    CartItemRepository.create(
                        CartItem(cart_id=user_cart.id, product_id=guest_item.product_id, quantity=guest_item.quantity)
                    )
            CartRepository.delete(guest_cart)

        db.session.refresh(user_cart)
        return _with_delivery_estimate(user_cart.to_dict())
