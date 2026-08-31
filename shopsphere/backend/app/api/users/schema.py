from marshmallow import Schema, fields, validate


class UpdateProfileSchema(Schema):
    name = fields.Str(required=False, validate=validate.Length(min=1, max=120))
    phone = fields.Str(required=False, validate=validate.Length(min=9, max=20))


class ChangePasswordSchema(Schema):
    current_password = fields.Str(required=True, load_only=True)
    new_password = fields.Str(required=True, load_only=True, validate=validate.Length(min=8))
