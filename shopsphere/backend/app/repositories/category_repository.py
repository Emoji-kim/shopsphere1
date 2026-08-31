from app.models.category import Category
from app.repositories.base import BaseRepository


class CategoryRepository(BaseRepository):
    model = Category

    @classmethod
    def get_by_slug(cls, slug: str):
        return Category.query.filter_by(slug=slug, is_deleted=False).first()

    @classmethod
    def list_top_level(cls, active_only=True):
        query = Category.query.filter(Category.parent_id.is_(None), Category.is_deleted.is_(False))
        if active_only:
            query = query.filter(Category.is_active.is_(True))
        return query.order_by(Category.display_order.asc()).all()

    @classmethod
    def list_all(cls):
        return Category.query.filter_by(is_deleted=False).order_by(Category.display_order.asc()).all()
