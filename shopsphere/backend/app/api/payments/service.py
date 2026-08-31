from app.extensions import db
from app.utils.exceptions import NotFoundError
from app.models.payment import Payment
from app.models.order import PaymentStatusEnum, OrderStatus
from app.api.payments.repository import PaymentRepository
from app.api.payments.validators import validate_can_mark_paid, validate_can_refund
from app.repositories.order_repository import OrderRepository
from app.logging.audit import record_activity
from app.api.notifications.service import NotificationService


class PaymentService:
    @staticmethod
    def create_pending(order_id: str, method: str, amount, phone_number: str = None,
                        mpesa_checkout_request_id: str = None) -> Payment:
        payment = Payment(
            order_id=order_id,
            method=method,
            amount=amount,
            status="pending",
            phone_number=phone_number,
            mpesa_checkout_request_id=mpesa_checkout_request_id,
        )
        return PaymentRepository.create(payment)

    @staticmethod
    def apply_mpesa_result(parsed: dict):
        """
        Applied from the mpesa module's callback route (and from
        verify_mpesa_status below for manual reconciliation). Idempotent:
        if this payment has already been resolved, a repeat callback
        (Safaricom retries) is a no-op rather than double-applying state.
        """
        payment = PaymentRepository.get_by_checkout_request_id(parsed["checkout_request_id"])
        if not payment:
            return  # Nothing to reconcile against — log upstream and move on.

        if payment.status in ("success", "failed"):
            return  # Already resolved — ignore a duplicate/retried callback.

        order = OrderRepository.get_by_id(payment.order_id)

        if parsed["success"]:
            payment.status = "success"
            payment.mpesa_receipt_number = parsed.get("receipt_number")
            if order:
                order.payment_status = PaymentStatusEnum.PAID
                order.order_status = OrderStatus.CONFIRMED
        else:
            payment.status = "failed"
            payment.result_desc = parsed.get("result_desc")
            if order:
                order.payment_status = PaymentStatusEnum.FAILED

        payment.raw_callback_payload = parsed
        db.session.commit()

        if order:
            if parsed["success"]:
                NotificationService.notify_payment_received(order)
            else:
                NotificationService.notify_payment_failed(order)

        record_activity(
            None, "payment.mpesa_result", target_type="payment", target_id=payment.id,
            details={"success": parsed["success"], "order_id": payment.order_id},
        )

    @staticmethod
    def verify_mpesa_status(checkout_request_id: str) -> dict:
        """Admin-triggered reconciliation for when a callback never arrived."""
        from app.api.mpesa.service import MpesaService

        result = MpesaService.query_stk_status(checkout_request_id)
        result_code = str(result.get("ResultCode"))

        if result_code == "0":
            PaymentService.apply_mpesa_result(
                {"checkout_request_id": checkout_request_id, "success": True, "result_desc": result.get("ResultDesc")}
            )
        elif not result.get("_stub"):
            PaymentService.apply_mpesa_result(
                {"checkout_request_id": checkout_request_id, "success": False, "result_desc": result.get("ResultDesc")}
            )

        return result

    @staticmethod
    def mark_cod_paid(payment_id: str, admin_user_id: str) -> Payment:
        payment = PaymentRepository.get_by_id(payment_id)
        if not payment:
            raise NotFoundError("Payment not found.")
        validate_can_mark_paid(payment)

        payment.status = "success"
        order = OrderRepository.get_by_id(payment.order_id)
        if order:
            order.payment_status = PaymentStatusEnum.PAID
        db.session.commit()

        if order:
            NotificationService.notify_payment_received(order)

        record_activity(admin_user_id, "payment.cod_marked_paid", target_type="payment", target_id=payment.id)
        return payment

    @staticmethod
    def refund(payment_id: str, admin_user_id: str, note: str = None) -> Payment:
        """
        Records a refund that has already been processed manually (e.g. via
        the Safaricom portal or cash handback) — this does NOT call an
        automated M-Pesa reversal API. Daraja's B2C reversal requires
        separate approval and is a genuinely manual admin process; this
        endpoint is the bookkeeping for it, not the mechanism.
        """
        payment = PaymentRepository.get_by_id(payment_id)
        if not payment:
            raise NotFoundError("Payment not found.")
        validate_can_refund(payment)

        payment.status = "refunded"
        payment.result_desc = note
        order = OrderRepository.get_by_id(payment.order_id)
        if order:
            order.payment_status = PaymentStatusEnum.REFUNDED
        db.session.commit()

        record_activity(
            admin_user_id, "payment.refunded", target_type="payment", target_id=payment.id, details={"note": note}
        )
        return payment

    @staticmethod
    def list_for_order(order_id: str) -> list:
        return PaymentRepository.list_for_order(order_id)

    @staticmethod
    def list_admin(filters: dict):
        return PaymentRepository.list_admin(
            status=filters.get("status"), method=filters.get("method"),
            page=filters.get("page", 1), per_page=filters.get("per_page", 20),
        )

    @staticmethod
    def get_admin_by_id(payment_id: str) -> Payment:
        payment = PaymentRepository.get_by_id(payment_id)
        if not payment:
            raise NotFoundError("Payment not found.")
        return payment
