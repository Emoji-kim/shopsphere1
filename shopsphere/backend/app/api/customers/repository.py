from sqlalchemy import or_

from app.models.user import User, UserRole


class CustomerRepository:
    @classmethod
    def get_by_id(cls, customer_id: str):
        return User.query.filter_by(id=customer_id, role=UserRole.CUSTOMER, is_deleted=False).first()

    @classmethod
    def list_customers(cls, search: str = None, page=1, per_page=20):
        query = User.query.filter_by(role=UserRole.CUSTOMER, is_deleted=False)
        if search:
            like = f"%{search}%"
            query = query.filter(or_(User.name.ilike(like), User.email.ilike(like), User.phone.ilike(like)))
        query = query.order_by(User.created_at.desc())
        return query.paginate(page=page, per_page=per_page, error_out=False)

    @classmethod
    def count_all(cls) -> int:
        return User.query.filter_by(role=UserRole.CUSTOMER, is_deleted=False).count()
