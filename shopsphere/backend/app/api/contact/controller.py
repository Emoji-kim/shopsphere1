from flask import request

from app.utils.response import success_response
from app.utils.pagination import get_pagination_params, serialize_pagination
from app.api.contact.schema import ContactFormSchema
from app.api.contact.service import ContactService

contact_schema = ContactFormSchema()


def submit_contact_form():
    data = contact_schema.load(request.get_json(silent=True) or {})
    message = ContactService.submit(data)
    return success_response(message.to_dict(), message="Message sent. We'll get back to you soon.", status_code=201)


def admin_list_messages():
    page, per_page = get_pagination_params()
    is_read_param = request.args.get("is_read")
    is_read = {"true": True, "false": False}.get(is_read_param) if is_read_param else None
    pagination = ContactService.list_admin(is_read=is_read, page=page, per_page=per_page)
    return success_response(serialize_pagination(pagination, lambda m: m.to_dict()))


def admin_get_message(message_id):
    message = ContactService.get_and_mark_read(message_id)
    return success_response(message.to_dict())


def admin_delete_message(message_id):
    ContactService.delete(message_id)
    return success_response(message="Message deleted.")
