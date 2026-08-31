from app.utils.exceptions import ValidationError


def validate_discount_below_price(price, discount_price):
    if discount_price is not None and price is not None and discount_price >= price:
        raise ValidationError("Discount price must be lower than the regular price.")
