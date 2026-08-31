from sqlalchemy import or_
from sqlalchemy.orm import joinedload, selectinload

from app.extensions import db
from app.models.product import Product, ProductStatus
from app.repositories.base import BaseRepository

# Product.to_dict() always touches .category (for category_slug) and
# .images (for gallery_images). Both relationships default to lazy='select'
# (one query per row, per relationship) — applied to every product-list
# query below, this was turning a 20-item listing into ~41 queries instead
# of 1-3. joinedload for category (many-to-one, single extra JOIN) and
# selectinload for images (one-to-many, a separate IN query — avoids
# multiplying result rows the way a JOIN would).
_EAGER_LOAD = (joinedload(Product.category), selectinload(Product.images))


class ProductRepository(BaseRepository):
    model = Product

    @classmethod
    def get_by_id(cls, id_):
        return Product.query.options(*_EAGER_LOAD).filter_by(id=id_).first()

    @classmethod
    def get_by_slug(cls, slug):
        return Product.query.options(*_EAGER_LOAD).filter_by(slug=slug, is_deleted=False).first()

    @classmethod
    def get_by_sku(cls, sku):
        return Product.query.filter_by(sku=sku, is_deleted=False).first()

    @classmethod
    def list_published(cls, category_slug=None, search=None, min_price=None, max_price=None,
                        brand=None, sort="newest", page=1, per_page=20):
        query = Product.query.options(*_EAGER_LOAD).filter(
            Product.status == ProductStatus.PUBLISHED, Product.is_deleted.is_(False)
        )

        if category_slug:
            query = query.join(Product.category).filter_by(slug=category_slug)
        if brand:
            query = query.filter(Product.brand.ilike(brand))
        if search:
            like = f"%{search}%"
            query = query.filter(
                or_(Product.name.ilike(like), Product.short_description.ilike(like), Product.brand.ilike(like))
            )
        if min_price is not None:
            query = query.filter(Product.price >= min_price)
        if max_price is not None:
            query = query.filter(Product.price <= max_price)

        if sort == "price_asc":
            query = query.order_by(Product.price.asc())
        elif sort == "price_desc":
            query = query.order_by(Product.price.desc())
        elif sort == "name":
            query = query.order_by(Product.name.asc())
        else:
            query = query.order_by(Product.created_at.desc())

        return query.paginate(page=page, per_page=per_page, error_out=False)

    @classmethod
    def list_featured(cls, limit=12):
        return (
            Product.query.options(*_EAGER_LOAD)
            .filter(
                Product.status == ProductStatus.PUBLISHED, Product.is_featured.is_(True), Product.is_deleted.is_(False)
            )
            .order_by(Product.created_at.desc())
            .limit(limit)
            .all()
        )

    @classmethod
    def list_latest(cls, limit=12):
        return (
            Product.query.options(*_EAGER_LOAD)
            .filter(Product.status == ProductStatus.PUBLISHED, Product.is_deleted.is_(False))
            .order_by(Product.created_at.desc())
            .limit(limit)
            .all()
        )

    @classmethod
    def list_related(cls, product: Product, limit=8):
        return (
            Product.query.options(*_EAGER_LOAD)
            .filter(
                Product.category_id == product.category_id,
                Product.id != product.id,
                Product.status == ProductStatus.PUBLISHED,
                Product.is_deleted.is_(False),
            )
            .limit(limit)
            .all()
        )

    @classmethod
    def list_all_admin(cls, status=None, category_id=None, page=1, per_page=20):
        query = Product.query.options(*_EAGER_LOAD).filter(Product.is_deleted.is_(False))
        if status:
            query = query.filter(Product.status == status)
        if category_id:
            query = query.filter(Product.category_id == category_id)
        query = query.order_by(Product.created_at.desc())
        return query.paginate(page=page, per_page=per_page, error_out=False)

    @classmethod
    def try_decrement_stock(cls, product_id: str, quantity: int) -> bool:
        """
        Atomic conditional UPDATE so two concurrent checkouts can't both
        succeed for the last unit. Does NOT commit — caller controls the
        transaction (see Phase 3 orders service). Carried over unchanged
        from the proven Phase 1 prototype.
        """
        result = db.session.execute(
            db.update(Product)
            .where(Product.id == product_id, Product.stock_quantity >= quantity)
            .values(stock_quantity=Product.stock_quantity - quantity)
        )
        return result.rowcount == 1

    @classmethod
    def restock(cls, product_id: str, quantity: int):
        db.session.execute(
            db.update(Product).where(Product.id == product_id).values(stock_quantity=Product.stock_quantity + quantity)
        )
