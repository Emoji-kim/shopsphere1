from app.models.contact_message import ContactMessage
from app.repositories.base import BaseRepository


class ContactMessageRepository(BaseRepository):
    model = ContactMessage

    @classmethod
    def list_admin(cls, is_read=None, page=1, per_page=20):
        query = ContactMessage.query
        if is_read is not None:
            query = query.filter(ContactMessage.is_read.is_(is_read))
        query = query.order_by(ContactMessage.created_at.desc())
        return query.paginate(page=page, per_page=per_page, error_out=False)
