import uuid
from datetime import datetime, timezone

from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.types import JSON

from app.extensions import db

# Real JSONB on Postgres (GIN-indexable); generic JSON fallback on SQLite so
# the test suite runs without a live Postgres instance.
PortableJSON = JSON().with_variant(JSONB(), "postgresql")


def generate_uuid() -> str:
    return str(uuid.uuid4())


class UUIDPKMixin:
    id = db.Column(db.String(36), primary_key=True, default=generate_uuid)


class TimestampMixin:
    created_at = db.Column(db.DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
    updated_at = db.Column(
        db.DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False,
    )


class SoftDeleteMixin:
    """
    Adds is_deleted + deleted_at instead of physically removing rows.
    Repositories that use this mixin must filter `is_deleted.is_(False)` in
    their default queries — see BaseRepository.
    """

    is_deleted = db.Column(db.Boolean, nullable=False, default=False, index=True)
    deleted_at = db.Column(db.DateTime(timezone=True), nullable=True)

    def soft_delete(self):
        self.is_deleted = True
        self.deleted_at = datetime.now(timezone.utc)
