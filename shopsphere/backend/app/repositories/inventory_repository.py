from app.models.inventory import InventoryLog
from app.repositories.base import BaseRepository


class InventoryLogRepository(BaseRepository):
    model = InventoryLog

    @classmethod
    def list_for_product(cls, product_id: str, page=1, per_page=20):
        query = InventoryLog.query.filter_by(product_id=product_id).order_by(InventoryLog.created_at.desc())
        return query.paginate(page=page, per_page=per_page, error_out=False)
