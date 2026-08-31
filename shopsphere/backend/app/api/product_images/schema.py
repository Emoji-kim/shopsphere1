from marshmallow import Schema, fields


class AddProductImageMetaSchema(Schema):
    alt_text = fields.Str(required=False, allow_none=True)
    is_main = fields.Bool(load_default=False)
    display_order = fields.Int(load_default=0)


class ReorderImageItemSchema(Schema):
    id = fields.Str(required=True)
    display_order = fields.Int(required=True)


class ReorderImagesSchema(Schema):
    items = fields.List(fields.Nested(ReorderImageItemSchema), required=True)
