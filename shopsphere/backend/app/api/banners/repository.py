from datetime import datetime, timezone

from app.models.banner import Banner
from app.repositories.base import BaseRepository


class BannerRepository(BaseRepository):
    model = Banner

    @classmethod
    def list_active(cls):
        now = datetime.now(timezone.utc)
        return (
            Banner.query.filter(
                Banner.is_active.is_(True),
                (Banner.starts_at.is_(None)) | (Banner.starts_at <= now),
                (Banner.ends_at.is_(None)) | (Banner.ends_at >= now),
            )
            .order_by(Banner.display_order.asc())
            .all()
        )

    @classmethod
    def list_all(cls):
        return Banner.query.order_by(Banner.display_order.asc()).all()
