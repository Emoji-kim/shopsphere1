from marshmallow import Schema, fields, validate


class AddCartItemSchema(Schema):
    product_id = fields.Str(required=True)
    quantity = fields.Int(required=True, validate=validate.Range(min=1))


class UpdateCartItemSchema(Schema):
    quantity = fields.Int(required=True, validate=validate.Range(min=1))
