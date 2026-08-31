from app.models.payment import Payment
from app.repositories.base import BaseRepository


class PaymentRepository(BaseRepository):
    model = Payment

    @classmethod
    def get_by_checkout_request_id(cls, checkout_request_id: str):
        return Payment.query.filter_by(mpesa_checkout_request_id=checkout_request_id).first()

    @classmethod
    def list_for_order(cls, order_id: str):
        return Payment.query.filter_by(order_id=order_id).order_by(Payment.created_at.desc()).all()

    @classmethod
    def list_admin(cls, status=None, method=None, page=1, per_page=20):
        query = Payment.query
        if status:
            query = query.filter(Payment.status == status)
        if method:
            query = query.filter(Payment.method == method)
        query = query.order_by(Payment.created_at.desc())
        return query.paginate(page=page, per_page=per_page, error_out=False)
