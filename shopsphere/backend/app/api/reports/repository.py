from app.models.order import Order, PaymentStatusEnum


class ReportsRepository:
    @staticmethod
    def list_paid_orders(start=None, end=None):
        query = Order.query.filter(Order.payment_status == PaymentStatusEnum.PAID)
        if start:
            query = query.filter(Order.created_at >= start)
        if end:
            query = query.filter(Order.created_at <= end)
        return query.order_by(Order.created_at.asc()).all()
