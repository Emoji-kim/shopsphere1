from app.extensions import db
from app.utils.exceptions import NotFoundError, ValidationError
from app.models.order import Order, OrderItem, OrderStatus, PaymentMethodEnum, PaymentStatusEnum
from app.models.inventory import InventoryChangeReason
from app.api.orders.repository import OrderRepository
from app.api.orders.validators import validate_checkout_business_rules, validate_cart_not_empty
from app.repositories.cart_repository import CartRepository, CartItemRepository
from app.api.inventory.service import InventoryService
from app.api.payments.service import PaymentService
from app.validators.common import normalize_kenyan_phone
from app.logging.audit import record_activity
from app.api.notifications.service import NotificationService


class OrderService:
    @staticmethod
    def checkout(user_id: str = None, guest_token: str = None, data: dict = None) -> Order:
        validate_checkout_business_rules(data)

        cart, _ = CartRepository.get_or_create(user_id=user_id, guest_token=guest_token)
        validate_cart_not_empty(cart)

        from app.seed import get_or_create_business_settings

        settings = get_or_create_business_settings()

        # --- Build order items with price snapshots, validating stock first ---
        order_items = []
        subtotal = 0
        for cart_item in cart.items:
            product = cart_item.product
            if not product:
                raise NotFoundError("One of the items in your cart no longer exists.")

            unit_price = product.effective_price
            line_total = unit_price * cart_item.quantity
            subtotal += line_total
            order_items.append(
                OrderItem(
                    product_id=product.id,
                    product_name=product.name,
                    unit_price=unit_price,
                    quantity=cart_item.quantity,
                    line_total=line_total,
                )
            )

        delivery_fee = settings.default_delivery_fee
        total_amount = subtotal + delivery_fee

        order = Order(
            customer_id=user_id,
            customer_name=data["customer_name"],
            customer_phone=normalize_kenyan_phone(data["customer_phone"]),
            customer_email=data.get("customer_email"),
            county=data["county"],
            town=data["town"],
            address=data["address"],
            delivery_notes=data.get("delivery_notes"),
            subtotal=subtotal,
            delivery_fee=delivery_fee,
            total_amount=total_amount,
            payment_method=PaymentMethodEnum(data["payment_method"]),
            payment_status=PaymentStatusEnum.PENDING,
            order_status=OrderStatus.PENDING,
            items=order_items,
        )
        db.session.add(order)
        db.session.flush()  # assigns order.id without committing yet

        # --- Single transaction: decrement stock for every item or roll back all ---
        try:
            for item in order_items:
                InventoryService.apply_change(
                    item.product_id, -item.quantity, InventoryChangeReason.SALE,
                    order_id=order.id, commit=False,
                )
            db.session.commit()
        except Exception:
            db.session.rollback()
            raise

        # --- Payment ---
        payment = PaymentService.create_pending(
            order.id, data["payment_method"], total_amount, phone_number=order.customer_phone
        )

        if order.payment_method == PaymentMethodEnum.MPESA:
            from app.api.mpesa.service import MpesaService
            from app.utils.exceptions import PaymentError

            try:
                stk_response = MpesaService.initiate_stk_push(order.customer_phone, total_amount, order.order_number)
                checkout_request_id = stk_response.get("CheckoutRequestID")
                order.mpesa_checkout_request_id = checkout_request_id
                payment.mpesa_checkout_request_id = checkout_request_id
                db.session.commit()
            except PaymentError:
                # Order still exists as PENDING/unpaid — customer can retry
                # payment without re-submitting the cart. Stock is not
                # rolled back: the order is real and items are reserved for
                # it until it's cancelled.
                db.session.commit()
                raise

        # Checkout consumes the cart.
        for cart_item in list(cart.items):
            CartItemRepository.delete(cart_item)

        record_activity(
            user_id, "order.created", target_type="order", target_id=order.id,
            details={"order_number": order.order_number, "total_amount": float(total_amount)},
        )
        NotificationService.notify_new_order(order)

        return order

    @staticmethod
    def get_by_order_number(order_number: str) -> Order:
        order = OrderRepository.get_by_order_number(order_number)
        if not order:
            raise NotFoundError("Order not found.")
        return order

    @staticmethod
    def track_order(order_number: str, phone: str) -> Order:
        """Public tracking guard: requires the checkout phone number so
        order numbers alone (somewhat guessable) can't expose a stranger's
        order and address."""
        order = OrderService.get_by_order_number(order_number)
        if order.customer_phone != normalize_kenyan_phone(phone):
            raise ValidationError("Order not found for that phone number.")
        return order

    @staticmethod
    def list_for_customer(customer_id: str, page=1, per_page=20):
        return OrderRepository.list_for_customer(customer_id, page=page, per_page=per_page)

    @staticmethod
    def list_admin(filters: dict):
        return OrderRepository.list_admin(
            order_status=filters.get("order_status"), payment_status=filters.get("payment_status"),
            page=filters.get("page", 1), per_page=filters.get("per_page", 20),
        )

    @staticmethod
    def get_admin_by_id(order_id: str) -> Order:
        order = OrderRepository.get_by_id(order_id)
        if not order:
            raise NotFoundError("Order not found.")
        return order

    @staticmethod
    def update_status(order_id: str, order_status: str = None, payment_status: str = None,
                       admin_user_id: str = None) -> Order:
        order = OrderService.get_admin_by_id(order_id)

        restocking_statuses = (OrderStatus.CANCELLED.value, OrderStatus.RETURNED.value)
        already_restocked = order.order_status.value in restocking_statuses
        if order_status in restocking_statuses and not already_restocked:
            reason = (
                InventoryChangeReason.CANCELLATION
                if order_status == OrderStatus.CANCELLED.value
                else InventoryChangeReason.RETURN
            )
            for item in order.items:
                InventoryService.apply_change(
                    item.product_id, item.quantity, reason, order_id=order.id,
                    changed_by_user_id=admin_user_id, commit=True,
                )

        if order_status is not None:
            order.order_status = OrderStatus(order_status)
        if payment_status is not None:
            order.payment_status = PaymentStatusEnum(payment_status)
        db.session.commit()

        record_activity(
            admin_user_id, "order.status_updated", target_type="order", target_id=order.id,
            details={"order_status": order_status, "payment_status": payment_status},
        )
        return order

    @staticmethod
    def get_invoice(order_id: str) -> dict:
        order = OrderService.get_admin_by_id(order_id)
        from app.seed import get_or_create_business_settings

        settings = get_or_create_business_settings()
        return {
            "business": settings.to_dict(),
            "order": order.to_dict(),
        }
