import enum

from app.extensions import db
from app.models.mixins import UUIDPKMixin, TimestampMixin


class InventoryChangeReason(str, enum.Enum):
    SALE = "sale"
    RESTOCK = "restock"
    RETURN = "return"
    MANUAL_ADJUSTMENT = "manual_adjustment"
    CANCELLATION = "cancellation"


class InventoryLog(db.Model, UUIDPKMixin, TimestampMixin):
    """One row per stock change. quantity_change is signed (+/-) so the
    running history can be summed to audit against the product's current
    stock_quantity at any time."""

    __tablename__ = "inventory_logs"

    product_id = db.Column(db.String(36), db.ForeignKey("products.id"), nullable=False, index=True)
    order_id = db.Column(db.String(36), db.ForeignKey("orders.id"), nullable=True)
    changed_by_user_id = db.Column(db.String(36), db.ForeignKey("users.id"), nullable=True)

    quantity_change = db.Column(db.Integer, nullable=False)
    reason = db.Column(db.Enum(InventoryChangeReason), nullable=False)
    stock_after = db.Column(db.Integer, nullable=False)
    note = db.Column(db.String(500), nullable=True)

    def to_dict(self):
        return {
            "id": self.id,
            "product_id": self.product_id,
            "order_id": self.order_id,
            "quantity_change": self.quantity_change,
            "reason": self.reason.value,
            "stock_after": self.stock_after,
            "note": self.note,
            "created_at": self.created_at.isoformat(),
        }
