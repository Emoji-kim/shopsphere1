from app.extensions import db
from app.utils.exceptions import NotFoundError
from app.api.customers.repository import CustomerRepository
from app.repositories.order_repository import OrderRepository
from app.logging.audit import record_activity


class CustomerService:
    @staticmethod
    def list_customers(search: str = None, page=1, per_page=20):
        return CustomerRepository.list_customers(search=search, page=page, per_page=per_page)

    @staticmethod
    def get_detail(customer_id: str) -> dict:
        customer = CustomerRepository.get_by_id(customer_id)
        if not customer:
            raise NotFoundError("Customer not found.")

        stats = OrderRepository.get_customer_stats(customer_id)
        recent_orders = OrderRepository.list_for_customer(customer_id, page=1, per_page=5)

        return {
            **customer.to_dict(),
            "order_count": stats["order_count"],
            "total_spent": stats["total_spent"],
            "recent_orders": [o.to_dict(include_items=False) for o in recent_orders.items],
        }

    @staticmethod
    def update_status(customer_id: str, is_active: bool, admin_user_id: str) -> dict:
        customer = CustomerRepository.get_by_id(customer_id)
        if not customer:
            raise NotFoundError("Customer not found.")

        customer.is_active = is_active
        db.session.commit()

        record_activity(
            admin_user_id, "customer.status_updated", target_type="user", target_id=customer_id,
            details={"is_active": is_active},
        )
        return customer.to_dict()
