from app.extensions import db
from app.models.mixins import UUIDPKMixin, TimestampMixin, PortableJSON


class ActivityLog(db.Model, UUIDPKMixin, TimestampMixin):
    """
    Persisted counterpart to app/logging/audit.py's log stream — this is
    what the admin dashboard queries ("recent activity"), while the logger
    is what an ops person tails in real time. Written together from the
    same call site so they never drift out of sync.
    """

    __tablename__ = "activity_logs"

    actor_user_id = db.Column(db.String(36), db.ForeignKey("users.id"), nullable=True)
    action = db.Column(db.String(100), nullable=False)  # e.g. "product.update"
    target_type = db.Column(db.String(50), nullable=True)  # e.g. "product"
    target_id = db.Column(db.String(36), nullable=True)
    details = db.Column(PortableJSON, nullable=True)

    def to_dict(self):
        return {
            "id": self.id,
            "actor_user_id": self.actor_user_id,
            "action": self.action,
            "target_type": self.target_type,
            "target_id": self.target_id,
            "details": self.details or {},
            "created_at": self.created_at.isoformat(),
        }
