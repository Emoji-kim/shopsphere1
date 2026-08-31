from marshmallow import Schema, fields, validate


class BannerWriteSchema(Schema):
    title = fields.Str(validate=validate.Length(min=1, max=255))
    subtitle = fields.Str(required=False, allow_none=True)
    image_url = fields.Str()
    link_url = fields.Str(required=False, allow_none=True)
    display_order = fields.Int(required=False)
    is_active = fields.Bool(required=False)
    starts_at = fields.DateTime(required=False, allow_none=True)
    ends_at = fields.DateTime(required=False, allow_none=True)


class ReorderBannerItemSchema(Schema):
    id = fields.Str(required=True)
    display_order = fields.Int(required=True)


class ReorderBannersSchema(Schema):
    items = fields.List(fields.Nested(ReorderBannerItemSchema), required=True, validate=validate.Length(min=1))
