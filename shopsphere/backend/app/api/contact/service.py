from app.extensions import db
from app.utils.exceptions import NotFoundError
from app.models.contact_message import ContactMessage
from app.api.contact.repository import ContactMessageRepository
from app.api.notifications.service import NotificationService
from app.integrations.email import EmailService


class ContactService:
    @staticmethod
    def submit(data: dict) -> ContactMessage:
        message = ContactMessage(
            name=data["name"],
            email=data["email"],
            phone=data.get("phone"),
            subject=data.get("subject"),
            message=data["message"],
        )
        ContactMessageRepository.create(message)

        NotificationService.notify_contact_message(message)

        from app.seed import get_or_create_business_settings

        settings = get_or_create_business_settings()
        if settings.email:
            EmailService.send(
                to=settings.email,
                subject=f"New contact message: {data.get('subject') or 'General inquiry'}",
                body=f"From: {data['name']} <{data['email']}>\n\n{data['message']}",
            )

        return message

    @staticmethod
    def list_admin(is_read: bool = None, page=1, per_page=20):
        return ContactMessageRepository.list_admin(is_read=is_read, page=page, per_page=per_page)

    @staticmethod
    def get_and_mark_read(message_id: str) -> ContactMessage:
        message = ContactMessageRepository.get_by_id(message_id)
        if not message:
            raise NotFoundError("Message not found.")
        if not message.is_read:
            message.is_read = True
            db.session.commit()
        return message

    @staticmethod
    def delete(message_id: str):
        message = ContactMessageRepository.get_by_id(message_id)
        if not message:
            raise NotFoundError("Message not found.")
        ContactMessageRepository.delete(message)
