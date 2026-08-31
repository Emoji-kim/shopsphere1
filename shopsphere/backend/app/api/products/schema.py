from marshmallow import Schema, fields, validate


class ProductWriteSchema(Schema):
    """Used for both create and update — required fields are enforced at
    create time by the service layer, since PUT allows partial updates."""

    name = fields.Str(validate=validate.Length(min=1, max=255))
    slug = fields.Str(required=False)
    description = fields.Str(required=False, allow_none=True)
    short_description = fields.Str(required=False, allow_none=True)

    price = fields.Decimal(as_string=False, validate=validate.Range(min=0))
    discount_price = fields.Decimal(as_string=False, required=False, allow_none=True, validate=validate.Range(min=0))

    sku = fields.Str(validate=validate.Length(min=1, max=64))
    brand = fields.Str(required=False, allow_none=True)

    stock_quantity = fields.Int(required=False, validate=validate.Range(min=0))
    low_stock_threshold = fields.Int(required=False, allow_none=True, validate=validate.Range(min=0))

    category_id = fields.Str()
    attributes = fields.Dict(required=False)

    main_image_url = fields.Str(required=False, allow_none=True)

    status = fields.Str(required=False, validate=validate.OneOf(["draft", "published", "archived"]))
    is_featured = fields.Bool(required=False)

    seo_title = fields.Str(required=False, allow_none=True)
    seo_description = fields.Str(required=False, allow_none=True)
    meta_keywords = fields.Str(required=False, allow_none=True)
    alt_text = fields.Str(required=False, allow_none=True)
