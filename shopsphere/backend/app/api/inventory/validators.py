from app.utils.exceptions import ValidationError


def validate_adjustment_wont_go_negative(product, quantity_change: int):
    if quantity_change < 0 and product.stock_quantity + quantity_change < 0:
        raise ValidationError(
            f"Adjustment would take '{product.name}' below zero stock (current: {product.stock_quantity})."
        )
