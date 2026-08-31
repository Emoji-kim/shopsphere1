import enum
import secrets
import string
from datetime import datetime, timezone

from app.extensions import db
from app.models.mixins import UUIDPKMixin, TimestampMixin


class OrderStatus(str, enum.Enum):
    PENDING = "pending"
    CONFIRMED = "confirmed"
    PACKED = "packed"
    OUT_FOR_DELIVERY = "out_for_delivery"
    DELIVERED = "delivered"
    CANCELLED = "cancelled"
    RETURNED = "returned"
    REFUNDED = "refunded"


class PaymentMethodEnum(str, enum.Enum):
    MPESA = "mpesa"
    COD = "cod"


class PaymentStatusEnum(str, enum.Enum):
    PENDING = "pending"
    PAID = "paid"
    FAILED = "failed"
    REFUNDED = "refunded"


def generate_order_number():
    """
    Order numbers are used as a lookup key (public tracking is gated on
    order_number + phone match, see OrderService.track_order) — the
    suffix needs to be genuinely unguessable, not just look random, so
    this uses `secrets` (CSPRNG) rather than the `random` module.
    """
    today = datetime.now(timezone.utc).strftime("%Y%m%d")
    suffix = "".join(secrets.choice(string.digits) for _ in range(5))
    return f"SS-{today}-{suffix}"


class Order(db.Model, UUIDPKMixin, TimestampMixin):
    __tablename__ = "orders"

    order_number = db.Column(db.String(32), unique=True, nullable=False, default=generate_order_number, index=True)

    # Guest checkout supported — customer_id is nullable.
    customer_id = db.Column(db.String(36), db.ForeignKey("users.id"), nullable=True, index=True)

    customer_name = db.Column(db.String(120), nullable=False)
    customer_phone = db.Column(db.String(20), nullable=False)
    customer_email = db.Column(db.String(255), nullable=True)

    county = db.Column(db.String(100), nullable=False)
    town = db.Column(db.String(100), nullable=False)
    address = db.Column(db.String(500), nullable=False)
    delivery_notes = db.Column(db.String(500), nullable=True)

    subtotal = db.Column(db.Numeric(12, 2), nullable=False)
    delivery_fee = db.Column(db.Numeric(12, 2), nullable=False, default=0)
    total_amount = db.Column(db.Numeric(12, 2), nullable=False)

    payment_method = db.Column(db.Enum(PaymentMethodEnum), nullable=False)
    payment_status = db.Column(db.Enum(PaymentStatusEnum), nullable=False, default=PaymentStatusEnum.PENDING)
    order_status = db.Column(db.Enum(OrderStatus), nullable=False, default=OrderStatus.PENDING, index=True)

    mpesa_checkout_request_id = db.Column(db.String(64), nullable=True, index=True)

    items = db.relationship("OrderItem", back_populates="order", cascade="all, delete-orphan")
    payments = db.relationship("Payment", back_populates="order", cascade="all, delete-orphan")

    def to_dict(self, include_items=True):
        data = {
            "id": self.id,
            "order_number": self.order_number,
            "customer_name": self.customer_name,
            "customer_phone": self.customer_phone,
            "customer_email": self.customer_email,
            "county": self.county,
            "town": self.town,
            "address": self.address,
            "delivery_notes": self.delivery_notes,
            "subtotal": float(self.subtotal),
            "delivery_fee": float(self.delivery_fee),
            "total_amount": float(self.total_amount),
            "payment_method": self.payment_method.value,
            "payment_status": self.payment_status.value,
            "order_status": self.order_status.value,
            "created_at": self.created_at.isoformat(),
        }
        if include_items:
            data["items"] = [item.to_dict() for item in self.items]
        return data


class OrderItem(db.Model, UUIDPKMixin):
    __tablename__ = "order_items"

    order_id = db.Column(db.String(36), db.ForeignKey("orders.id"), nullable=False, index=True)
    product_id = db.Column(db.String(36), db.ForeignKey("products.id"), nullable=False, index=True)

    product_name = db.Column(db.String(255), nullable=False)
    unit_price = db.Column(db.Numeric(12, 2), nullable=False)
    quantity = db.Column(db.Integer, nullable=False)
    line_total = db.Column(db.Numeric(12, 2), nullable=False)

    order = db.relationship("Order", back_populates="items")
    product = db.relationship("Product")

    def to_dict(self):
        return {
            "id": self.id,
            "product_id": self.product_id,
            "product_name": self.product_name,
            "unit_price": float(self.unit_price),
            "quantity": self.quantity,
            "line_total": float(self.line_total),
        }
