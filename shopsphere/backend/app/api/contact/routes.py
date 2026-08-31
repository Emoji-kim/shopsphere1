from flask import Blueprint

from app.api.contact import controller
from app.decorators.auth_decorators import admin_required
from app.extensions import limiter

contact_bp = Blueprint("contact", __name__, url_prefix="/api/v1/contact")
admin_contact_bp = Blueprint("admin_contact", __name__, url_prefix="/api/v1/admin/contact-messages")

contact_bp.route("", methods=["POST"])(limiter.limit("5 per hour")(controller.submit_contact_form))

admin_contact_bp.route("", methods=["GET"])(admin_required(controller.admin_list_messages))
admin_contact_bp.route("/<message_id>", methods=["GET"])(admin_required(controller.admin_get_message))
admin_contact_bp.route("/<message_id>", methods=["DELETE"])(admin_required(controller.admin_delete_message))
