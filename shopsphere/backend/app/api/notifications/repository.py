from app.models.notification import Notification
from app.repositories.base import BaseRepository


class NotificationRepository(BaseRepository):
    model = Notification

    @classmethod
    def list_admin(cls, is_read=None, page=1, per_page=20):
        query = Notification.query
        if is_read is not None:
            query = query.filter(Notification.is_read.is_(is_read))
        query = query.order_by(Notification.created_at.desc())
        return query.paginate(page=page, per_page=per_page, error_out=False)

    @classmethod
    def unread_count(cls) -> int:
        return Notification.query.filter_by(is_read=False).count()

    @classmethod
    def mark_all_read(cls):
        from app.extensions import db

        Notification.query.filter_by(is_read=False).update({"is_read": True})
        db.session.commit()
