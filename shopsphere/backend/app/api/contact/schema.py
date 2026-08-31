from marshmallow import Schema, fields, validate


class ContactFormSchema(Schema):
    name = fields.Str(required=True, validate=validate.Length(min=1, max=120))
    email = fields.Email(required=True)
    phone = fields.Str(required=False, allow_none=True)
    subject = fields.Str(required=False, allow_none=True)
    message = fields.Str(required=True, validate=validate.Length(min=1, max=5000))
