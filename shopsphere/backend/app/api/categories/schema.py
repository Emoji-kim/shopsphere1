from marshmallow import Schema, fields, validate


class AttributeFieldSchema(Schema):
    key = fields.Str(required=True)
    label = fields.Str(required=True)
    type = fields.Str(required=True, validate=validate.OneOf(["string", "number", "boolean"]))
    required = fields.Bool(load_default=False)


class CategoryWriteSchema(Schema):
    """Used for both create and update — create enforces required fields
    at the service layer since PUT allows partial updates."""

    name = fields.Str(validate=validate.Length(min=1, max=120))
    slug = fields.Str(required=False)
    parent_id = fields.Str(required=False, allow_none=True)
    image_url = fields.Str(required=False, allow_none=True)
    display_order = fields.Int(required=False)
    attribute_schema = fields.List(fields.Nested(AttributeFieldSchema), required=False)
    seo_title = fields.Str(required=False, allow_none=True)
    seo_description = fields.Str(required=False, allow_none=True)
    is_active = fields.Bool(required=False)


class ReorderItemSchema(Schema):
    id = fields.Str(required=True)
    display_order = fields.Int(required=True)


class ReorderCategoriesSchema(Schema):
    items = fields.List(fields.Nested(ReorderItemSchema), required=True, validate=validate.Length(min=1))
