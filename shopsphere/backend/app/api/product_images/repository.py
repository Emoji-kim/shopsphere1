from app.models.product_image import ProductImage
from app.repositories.base import BaseRepository


class ProductImageRepository(BaseRepository):
    model = ProductImage

    @classmethod
    def list_for_product(cls, product_id: str):
        return ProductImage.query.filter_by(product_id=product_id).order_by(ProductImage.display_order.asc()).all()
