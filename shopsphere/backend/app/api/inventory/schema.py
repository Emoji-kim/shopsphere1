from marshmallow import Schema, fields, validate


class ManualAdjustmentSchema(Schema):
    product_id = fields.Str(required=True)
    quantity_change = fields.Int(required=True, validate=validate.NoneOf([0]))
    note = fields.Str(required=False, allow_none=True)
