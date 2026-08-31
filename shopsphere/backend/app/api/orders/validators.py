from app.utils.exceptions import ValidationError
from app.validators.common import is_valid_kenyan_phone


def validate_checkout_business_rules(data: dict):
    if not is_valid_kenyan_phone(data["customer_phone"]):
        raise ValidationError("Phone number must be a valid Kenyan number (07XXXXXXXX or 254XXXXXXXXX).")


def validate_cart_not_empty(cart):
    if not cart.items:
        raise ValidationError("Your cart is empty.")
