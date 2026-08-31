from marshmallow import Schema, fields, validate


class UpdateSettingsSchema(Schema):
    business_name = fields.Str(required=False, validate=validate.Length(min=1, max=255))
    logo_url = fields.Str(required=False, allow_none=True)
    phone = fields.Str(required=False, allow_none=True)
    email = fields.Email(required=False, allow_none=True)
    whatsapp_number = fields.Str(required=False, allow_none=True)
    address = fields.Str(required=False, allow_none=True)
    business_hours = fields.Str(required=False, allow_none=True)
    currency = fields.Str(required=False, validate=validate.Length(min=3, max=10))
    tax_rate_percent = fields.Decimal(as_string=False, required=False, validate=validate.Range(min=0, max=100))
    default_delivery_fee = fields.Decimal(as_string=False, required=False, validate=validate.Range(min=0))
    social_links = fields.Dict(required=False)
