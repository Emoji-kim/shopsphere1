from flask import request

from app.utils.response import success_response
from app.api.whatsapp.service import WhatsAppService
from app.repositories.product_repository import ProductRepository
from app.utils.exceptions import NotFoundError, ValidationError


def support_link():
    link = WhatsAppService.support_link()
    return success_response({"link": link})


def product_share_link(slug):
    product = ProductRepository.get_by_slug(slug)
    if not product:
        raise NotFoundError(f"Product '{slug}' not found.")
    link = WhatsAppService.product_share_link(product)
    return success_response({"link": link})


def order_assistance_link(order_number):
    """Public but phone-gated, same guard as order tracking — order
    numbers alone are somewhat guessable, so this confirms the requester
    knows the checkout phone number before handing back a link."""
    phone = request.args.get("phone")
    if not phone:
        raise ValidationError("Phone number is required.")

    from app.api.orders.service import OrderService

    order = OrderService.track_order(order_number, phone)
    link = WhatsAppService.order_assistance_link(order)
    return success_response({"link": link})
