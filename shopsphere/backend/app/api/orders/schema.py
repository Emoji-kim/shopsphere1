from marshmallow import Schema, fields, validate


class CheckoutSchema(Schema):
    """Checkout no longer carries `items` — it operates on whatever is
    currently in the caller's cart (see resolve_cart_identity), matching
    how a real multi-request shopping flow works."""

    customer_name = fields.Str(required=True, validate=validate.Length(min=1, max=120))
    customer_phone = fields.Str(required=True, validate=validate.Length(min=9, max=20))
    customer_email = fields.Email(required=False, allow_none=True)

    county = fields.Str(required=True)
    town = fields.Str(required=True)
    address = fields.Str(required=True)
    delivery_notes = fields.Str(required=False, allow_none=True)

    payment_method = fields.Str(required=True, validate=validate.OneOf(["mpesa", "cod"]))


class UpdateOrderStatusSchema(Schema):
    order_status = fields.Str(
        required=False,
        validate=validate.OneOf(
            ["pending", "confirmed", "packed", "out_for_delivery", "delivered", "cancelled", "returned", "refunded"]
        ),
    )
    payment_status = fields.Str(required=False, validate=validate.OneOf(["pending", "paid", "failed", "refunded"]))
