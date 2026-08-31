from marshmallow import Schema, fields


class RefundSchema(Schema):
    note = fields.Str(required=False, allow_none=True)
