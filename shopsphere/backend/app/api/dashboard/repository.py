from datetime import datetime, timezone
from sqlalchemy import func

from app.extensions import db
from app.models.order import Order, OrderItem, OrderStatus, PaymentStatusEnum
from app.models.product import Product, ProductStatus
from app.models.user import User, UserRole
from app.models.activity_log import ActivityLog


class DashboardRepository:
    @staticmethod
    def revenue_since(since_dt) -> float:
        total = db.session.query(func.coalesce(func.sum(Order.total_amount), 0)).filter(
            Order.created_at >= since_dt, Order.payment_status == PaymentStatusEnum.PAID
        ).scalar()
        return float(total)

    @staticmethod
    def order_count_since(since_dt) -> int:
        return db.session.query(func.count(Order.id)).filter(Order.created_at >= since_dt).scalar()

    @staticmethod
    def pending_orders_count() -> int:
        return db.session.query(func.count(Order.id)).filter(Order.order_status == OrderStatus.PENDING).scalar()

    @staticmethod
    def total_customers_count() -> int:
        return db.session.query(func.count(User.id)).filter(
            User.role == UserRole.CUSTOMER, User.is_deleted.is_(False)
        ).scalar()

    @staticmethod
    def products_in_stock_count() -> int:
        return db.session.query(func.count(Product.id)).filter(
            Product.status == ProductStatus.PUBLISHED, Product.is_deleted.is_(False), Product.stock_quantity > 0
        ).scalar()

    @staticmethod
    def low_stock_count(default_threshold: int) -> int:
        return Product.query.filter(
            Product.status == ProductStatus.PUBLISHED,
            Product.is_deleted.is_(False),
            Product.stock_quantity > 0,
            Product.stock_quantity <= func.coalesce(Product.low_stock_threshold, default_threshold),
        ).count()

    @staticmethod
    def out_of_stock_count() -> int:
        return db.session.query(func.count(Product.id)).filter(
            Product.status == ProductStatus.PUBLISHED, Product.is_deleted.is_(False), Product.stock_quantity == 0
        ).scalar()

    @staticmethod
    def recent_orders(limit=5) -> list:
        return Order.query.order_by(Order.created_at.desc()).limit(limit).all()

    @staticmethod
    def recent_customers(limit=5) -> list:
        return (
            User.query.filter_by(role=UserRole.CUSTOMER, is_deleted=False)
            .order_by(User.created_at.desc())
            .limit(limit)
            .all()
        )

    @staticmethod
    def best_selling_products(limit=5) -> list:
        """Ranked by total quantity sold across all order items — a simple
        join+group-by, portable across Postgres and SQLite."""
        rows = (
            db.session.query(
                OrderItem.product_id,
                OrderItem.product_name,
                func.sum(OrderItem.quantity).label("total_quantity"),
                func.sum(OrderItem.line_total).label("total_revenue"),
            )
            .group_by(OrderItem.product_id, OrderItem.product_name)
            .order_by(func.sum(OrderItem.quantity).desc())
            .limit(limit)
            .all()
        )
        return [
            {
                "product_id": row.product_id,
                "product_name": row.product_name,
                "total_quantity": int(row.total_quantity),
                "total_revenue": float(row.total_revenue),
            }
            for row in rows
        ]

    @staticmethod
    def recent_activity(limit=10) -> list:
        return ActivityLog.query.order_by(ActivityLog.created_at.desc()).limit(limit).all()
