from datetime import datetime, timezone

from app.extensions import db
from app.models.mixins import UUIDPKMixin, TimestampMixin


class PasswordResetToken(db.Model, UUIDPKMixin, TimestampMixin):
    __tablename__ = "password_reset_tokens"

    user_id = db.Column(db.String(36), db.ForeignKey("users.id"), nullable=False, index=True)
    token_hash = db.Column(db.String(255), nullable=False, unique=True)
    expires_at = db.Column(db.DateTime(timezone=True), nullable=False)
    used_at = db.Column(db.DateTime(timezone=True), nullable=True)

    @property
    def is_valid(self) -> bool:
        expires_at = self.expires_at
        # SQLite doesn't actually persist tzinfo even on a timezone=True
        # column, so a value read back from the DB in tests can come back
        # naive. Treat naive values as UTC rather than letting the compare
        # raise on Postgres-vs-SQLite behavior differences.
        if expires_at.tzinfo is None:
            expires_at = expires_at.replace(tzinfo=timezone.utc)
        return self.used_at is None and datetime.now(timezone.utc) < expires_at
