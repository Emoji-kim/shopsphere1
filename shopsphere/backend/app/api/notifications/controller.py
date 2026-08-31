from flask import request

from app.utils.response import success_response
from app.utils.pagination import get_pagination_params, serialize_pagination
from app.api.notifications.service import NotificationService


def list_notifications():
    page, per_page = get_pagination_params()
    is_read_param = request.args.get("is_read")
    is_read = {"true": True, "false": False}.get(is_read_param) if is_read_param else None

    pagination = NotificationService.list_admin(is_read=is_read, page=page, per_page=per_page)
    result = serialize_pagination(pagination, lambda n: n.to_dict())
    result["unread_count"] = NotificationService.unread_count()
    return success_response(result)


def mark_read(notification_id):
    notification = NotificationService.mark_read(notification_id)
    return success_response(notification.to_dict(), message="Notification marked as read.")


def mark_all_read():
    NotificationService.mark_all_read()
    return success_response(message="All notifications marked as read.")
