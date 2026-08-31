from app.extensions import db
from app.utils.exceptions import NotFoundError
from app.models.notification import Notification, NotificationType
from app.api.notifications.repository import NotificationRepository


class NotificationService:
    """
    A leaf service — orders/payments/contact call INTO this to raise admin
    alerts (notify_new_order, etc.); this module never calls back into
    them, which is what keeps the dependency graph acyclic.
    """

    @staticmethod
    def create(notif_type: NotificationType, title: str, body: str = None, data: dict = None) -> Notification:
        notification = Notification(type=notif_type, title=title, body=body, data=data)
        return NotificationRepository.create(notification)

    @staticmethod
    def notify_new_order(order) -> Notification:
        return NotificationService.create(
            NotificationType.NEW_ORDER,
            f"New order {order.order_number}",
            body=f"{order.customer_name} placed an order for KES {float(order.total_amount):,.2f}.",
            data={"order_id": order.id, "order_number": order.order_number},
        )

    @staticmethod
    def notify_payment_received(order) -> Notification:
        return NotificationService.create(
            NotificationType.PAYMENT_RECEIVED,
            f"Payment received for {order.order_number}",
            data={"order_id": order.id},
        )

    @staticmethod
    def notify_payment_failed(order) -> Notification:
        return NotificationService.create(
            NotificationType.PAYMENT_FAILED,
            f"Payment failed for {order.order_number}",
            data={"order_id": order.id},
        )

    @staticmethod
    def notify_contact_message(contact_message) -> Notification:
        return NotificationService.create(
            NotificationType.CONTACT_MESSAGE,
            f"New message from {contact_message.name}",
            body=contact_message.message[:200],
            data={"contact_message_id": contact_message.id},
        )

    @staticmethod
    def list_admin(is_read: bool = None, page=1, per_page=20):
        return NotificationRepository.list_admin(is_read=is_read, page=page, per_page=per_page)

    @staticmethod
    def unread_count() -> int:
        return NotificationRepository.unread_count()

    @staticmethod
    def mark_read(notification_id: str) -> Notification:
        notification = NotificationRepository.get_by_id(notification_id)
        if not notification:
            raise NotFoundError("Notification not found.")
        notification.is_read = True
        db.session.commit()
        return notification

    @staticmethod
    def mark_all_read():
        NotificationRepository.mark_all_read()
