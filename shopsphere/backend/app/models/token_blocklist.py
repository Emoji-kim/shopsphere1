from datetime import datetime, timezone

from app.extensions import db
from app.models.mixins import UUIDPKMixin


class TokenBlocklist(db.Model, UUIDPKMixin):
    """A revoked token's jti. Checked on every request via
    middleware/jwt_callbacks.py:check_if_token_revoked. Prune old rows past
    their token's expiry with a periodic job once Celery is wired up."""

    __tablename__ = "token_blocklist"

    jti = db.Column(db.String(36), nullable=False, unique=True, index=True)
    revoked_at = db.Column(db.DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
