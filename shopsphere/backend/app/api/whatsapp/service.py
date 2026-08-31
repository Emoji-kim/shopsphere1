from urllib.parse import quote

from app.utils.exceptions import ValidationError
from app.validators.common import normalize_kenyan_phone

# Human-friendly phrasing per order status, used to build the pre-filled
# message an admin sends when notifying a customer of a status change.
_STATUS_MESSAGES = {
    "confirmed": "Good news — your order {order_number} has been confirmed and is being prepared.",
    "packed": "Your order {order_number} has been packed and is ready for delivery.",
    "out_for_delivery": "Your order {order_number} is out for delivery — it should arrive soon!",
    "delivered": "Your order {order_number} has been delivered. Thanks for shopping with us!",
    "cancelled": "Your order {order_number} has been cancelled. Let us know if you have questions.",
    "returned": "We've received your return for order {order_number}. We'll follow up on next steps.",
}


class WhatsAppService:
    """
    Click-to-chat (wa.me) link generation — no message-sending API, no
    Meta Business Account needed. The admin or customer clicks the link
    and sends the pre-filled message themselves through their own
    WhatsApp app. "safe_*" variants return None instead of raising when
    the business hasn't configured a WhatsApp number yet, so they can be
    embedded directly into API responses (e.g. order details) without
    breaking the endpoint for stores that haven't set this up.
    """

    @staticmethod
    def generate_link(phone_number: str, message: str = None) -> str:
        normalized = normalize_kenyan_phone(phone_number)
        link = f"https://wa.me/{normalized}"
        if message:
            link += f"?text={quote(message)}"
        return link

    @staticmethod
    def _business_whatsapp_number():
        from app.seed import get_or_create_business_settings

        return get_or_create_business_settings().whatsapp_number

    # --- Customer support (general) ---

    @staticmethod
    def support_link() -> str:
        number = WhatsAppService._business_whatsapp_number()
        if not number:
            raise ValidationError("WhatsApp support is not configured yet.")
        return WhatsAppService.generate_link(number, "Hi! I'd like some help with an order.")

    @staticmethod
    def safe_support_link():
        try:
            return WhatsAppService.support_link()
        except ValidationError:
            return None

    # --- Sales: product inquiries / sharing ---

    @staticmethod
    def product_share_link(product) -> str:
        from flask import current_app

        product_url = f"{current_app.config['FRONTEND_BASE_URL']}/products/{product.slug}"
        number = WhatsAppService._business_whatsapp_number()

        if number:
            # Business number configured — frame as a sales inquiry direct
            # to the store ("is this in stock?"), not a share-with-a-friend.
            message = (
                f"Hi! I'm interested in {product.name} (KES {float(product.effective_price):,.2f}).\n{product_url}"
            )
            return WhatsAppService.generate_link(number, message)

        # No business number configured — generic share-with-anyone link
        # (no destination number) so the frontend can still offer sharing.
        message = f"Check out {product.name} — KES {float(product.effective_price):,.2f}\n{product_url}"
        return f"https://wa.me/?text={quote(message)}"

    # --- Order communication ---

    @staticmethod
    def order_confirmation_link(order) -> str:
        number = WhatsAppService._business_whatsapp_number()
        if not number:
            raise ValidationError("WhatsApp is not configured yet.")

        message = (
            f"Hi {order.customer_name}, thank you for your order {order.order_number}! "
            f"Total: KES {float(order.total_amount):,.2f}. We'll update you as it progresses."
        )
        return WhatsAppService.generate_link(order.customer_phone, message)

    @staticmethod
    def safe_order_confirmation_link(order):
        try:
            return WhatsAppService.order_confirmation_link(order)
        except ValidationError:
            return None

    @staticmethod
    def order_status_link(order) -> str:
        """
        Generates a link addressed to the CUSTOMER (not the business) with
        a pre-filled status update — the admin clicks this from the order
        detail view to notify the customer after changing order_status.
        """
        status = order.order_status.value if hasattr(order.order_status, "value") else order.order_status
        template = _STATUS_MESSAGES.get(status)
        if not template:
            raise ValidationError(f"No WhatsApp message template for status '{status}'.")

        message = template.format(order_number=order.order_number)
        return WhatsAppService.generate_link(order.customer_phone, message)

    @staticmethod
    def safe_order_status_link(order):
        try:
            return WhatsAppService.order_status_link(order)
        except ValidationError:
            return None

    @staticmethod
    def payment_confirmation_link(order) -> str:
        message = (
            f"Hi {order.customer_name}, we've received payment for order {order.order_number}. "
            f"Thank you!"
        )
        return WhatsAppService.generate_link(order.customer_phone, message)

    @staticmethod
    def safe_payment_confirmation_link(order):
        try:
            return WhatsAppService.payment_confirmation_link(order)
        except ValidationError:
            return None

    # --- Order-specific customer support ---

    @staticmethod
    def order_assistance_link(order) -> str:
        number = WhatsAppService._business_whatsapp_number()
        if not number:
            raise ValidationError("WhatsApp support is not configured yet.")

        message = f"Hi! I need help with order {order.order_number}."
        return WhatsAppService.generate_link(number, message)

    @staticmethod
    def safe_order_assistance_link(order):
        try:
            return WhatsAppService.order_assistance_link(order)
        except ValidationError:
            return None
