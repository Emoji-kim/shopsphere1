from app.models.order import Order
from app.repositories.base import BaseRepository


class OrderRepository(BaseRepository):
    model = Order

    @classmethod
    def get_by_order_number(cls, order_number: str):
        return Order.query.filter_by(order_number=order_number).first()

    @classmethod
    def list_admin(cls, order_status=None, payment_status=None, page=1, per_page=20):
        query = Order.query
        if order_status:
            query = query.filter(Order.order_status == order_status)
        if payment_status:
            query = query.filter(Order.payment_status == payment_status)
        query = query.order_by(Order.created_at.desc())
        return query.paginate(page=page, per_page=per_page, error_out=False)

    @classmethod
    def list_for_customer(cls, customer_id: str, page=1, per_page=20):
        query = Order.query.filter_by(customer_id=customer_id).order_by(Order.created_at.desc())
        return query.paginate(page=page, per_page=per_page, error_out=False)

    @classmethod
    def get_customer_stats(cls, customer_id: str) -> dict:
        from sqlalchemy import func
        from app.extensions import db
        from app.models.order import PaymentStatusEnum

        order_count = db.session.query(func.count(Order.id)).filter(Order.customer_id == customer_id).scalar()
        total_spent = db.session.query(func.coalesce(func.sum(Order.total_amount), 0)).filter(
            Order.customer_id == customer_id, Order.payment_status == PaymentStatusEnum.PAID
        ).scalar()
        return {"order_count": order_count, "total_spent": float(total_spent)}

    @classmethod
    def list_recent(cls, limit=5):
        return Order.query.order_by(Order.created_at.desc()).limit(limit).all()
