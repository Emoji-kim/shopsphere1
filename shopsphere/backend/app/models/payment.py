from app.extensions import db
from app.models.mixins import UUIDPKMixin, TimestampMixin, PortableJSON


class Payment(db.Model, UUIDPKMixin, TimestampMixin):
    __tablename__ = "payments"

    order_id = db.Column(db.String(36), db.ForeignKey("orders.id"), nullable=False, index=True)

    method = db.Column(db.String(20), nullable=False)  # "mpesa" | "cod"
    amount = db.Column(db.Numeric(12, 2), nullable=False)
    status = db.Column(db.String(20), nullable=False, default="pending")  # pending|success|failed|refunded

    phone_number = db.Column(db.String(20), nullable=True)
    mpesa_checkout_request_id = db.Column(db.String(64), nullable=True, index=True)
    mpesa_receipt_number = db.Column(db.String(64), nullable=True)
    result_desc = db.Column(db.String(255), nullable=True)

    raw_callback_payload = db.Column(PortableJSON, nullable=True)

    order = db.relationship("Order", back_populates="payments")

    def to_dict(self):
        return {
            "id": self.id,
            "order_id": self.order_id,
            "method": self.method,
            "amount": float(self.amount),
            "status": self.status,
            "phone_number": self.phone_number,
            "mpesa_receipt_number": self.mpesa_receipt_number,
            "result_desc": self.result_desc,
            "created_at": self.created_at.isoformat(),
        }
