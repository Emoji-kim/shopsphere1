import enum

from app.extensions import db
from app.models.mixins import UUIDPKMixin, TimestampMixin, SoftDeleteMixin, PortableJSON


class ProductStatus(str, enum.Enum):
    DRAFT = "draft"
    PUBLISHED = "published"
    ARCHIVED = "archived"


class Product(db.Model, UUIDPKMixin, TimestampMixin, SoftDeleteMixin):
    __tablename__ = "products"

    name = db.Column(db.String(255), nullable=False)
    slug = db.Column(db.String(280), unique=True, nullable=False, index=True)
    description = db.Column(db.Text, nullable=True)
    short_description = db.Column(db.String(500), nullable=True)

    price = db.Column(db.Numeric(12, 2), nullable=False)
    discount_price = db.Column(db.Numeric(12, 2), nullable=True)

    sku = db.Column(db.String(64), unique=True, nullable=False, index=True)
    brand = db.Column(db.String(120), nullable=True)

    stock_quantity = db.Column(db.Integer, nullable=False, default=0)
    low_stock_threshold = db.Column(db.Integer, nullable=True)

    category_id = db.Column(db.String(36), db.ForeignKey("categories.id"), nullable=False, index=True)
    category = db.relationship("Category", back_populates="products")

    # Category-specific fields; validated against category.attribute_schema
    # at the service layer.
    attributes = db.Column(PortableJSON, nullable=False, default=dict)

    main_image_url = db.Column(db.String(500), nullable=True)

    status = db.Column(db.Enum(ProductStatus), nullable=False, default=ProductStatus.DRAFT, index=True)
    is_featured = db.Column(db.Boolean, nullable=False, default=False)

    seo_title = db.Column(db.String(255), nullable=True)
    seo_description = db.Column(db.String(500), nullable=True)
    meta_keywords = db.Column(db.String(500), nullable=True)
    alt_text = db.Column(db.String(255), nullable=True)

    images = db.relationship("ProductImage", back_populates="product", cascade="all, delete-orphan",
                              order_by="ProductImage.display_order")

    @property
    def is_in_stock(self) -> bool:
        return self.stock_quantity > 0

    @property
    def is_low_stock(self) -> bool:
        from flask import current_app

        threshold = self.low_stock_threshold or current_app.config.get("DEFAULT_LOW_STOCK_THRESHOLD", 5)
        return 0 < self.stock_quantity <= threshold

    @property
    def effective_price(self):
        return self.discount_price if self.discount_price is not None else self.price

    def to_dict(self, detailed=False):
        data = {
            "id": self.id,
            "name": self.name,
            "slug": self.slug,
            "short_description": self.short_description,
            "price": float(self.price),
            "discount_price": float(self.discount_price) if self.discount_price is not None else None,
            "effective_price": float(self.effective_price),
            "sku": self.sku,
            "brand": self.brand,
            "stock_quantity": self.stock_quantity,
            "is_in_stock": self.is_in_stock,
            "is_low_stock": self.is_low_stock,
            "category_id": self.category_id,
            "category_slug": self.category.slug if self.category else None,
            "attributes": self.attributes or {},
            "main_image_url": self.main_image_url,
            "gallery_images": [img.to_dict() for img in self.images],
            "status": self.status.value,
            "is_featured": self.is_featured,
        }
        if detailed:
            data.update(
                {
                    "description": self.description,
                    "seo_title": self.seo_title,
                    "seo_description": self.seo_description,
                    "meta_keywords": self.meta_keywords,
                    "alt_text": self.alt_text,
                    "low_stock_threshold": self.low_stock_threshold,
                    "created_at": self.created_at.isoformat(),
                    "updated_at": self.updated_at.isoformat(),
                }
            )
        return data
