import enum

from app.extensions import db
from app.models.mixins import UUIDPKMixin, TimestampMixin, PortableJSON


class NotificationType(str, enum.Enum):
    NEW_ORDER = "new_order"
    LOW_STOCK = "low_stock"
    PAYMENT_RECEIVED = "payment_received"
    PAYMENT_FAILED = "payment_failed"
    CONTACT_MESSAGE = "contact_message"


class Notification(db.Model, UUIDPKMixin, TimestampMixin):
    """Admin-facing alerts. recipient_user_id is nullable for now since
    there's only one admin — becomes required once roles like 'manager'
    exist and notifications need targeting."""

    __tablename__ = "notifications"

    recipient_user_id = db.Column(db.String(36), db.ForeignKey("users.id"), nullable=True)
    type = db.Column(db.Enum(NotificationType), nullable=False)
    title = db.Column(db.String(255), nullable=False)
    body = db.Column(db.String(1000), nullable=True)
    data = db.Column(PortableJSON, nullable=True)  # e.g. {"order_id": "..."}
    is_read = db.Column(db.Boolean, nullable=False, default=False)

    def to_dict(self):
        return {
            "id": self.id,
            "type": self.type.value,
            "title": self.title,
            "body": self.body,
            "data": self.data or {},
            "is_read": self.is_read,
            "created_at": self.created_at.isoformat(),
        }
