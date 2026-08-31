from app.utils.exceptions import ValidationError


def validate_requested_quantity_available(product, quantity: int):
    """
    Soft check at add-to-cart time — gives immediate feedback in the UI.
    This is NOT the authoritative check: the atomic decrement at checkout
    (InventoryService.apply_change) is what actually prevents overselling,
    since stock can change between adding to cart and checking out.
    """
    if not product:
        raise ValidationError("Product not found.")
    if product.stock_quantity < quantity:
        raise ValidationError(f"Only {product.stock_quantity} unit(s) of '{product.name}' left in stock.")
