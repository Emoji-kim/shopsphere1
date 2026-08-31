from marshmallow import Schema, fields


class UpdateCustomerStatusSchema(Schema):
    is_active = fields.Bool(required=True)
