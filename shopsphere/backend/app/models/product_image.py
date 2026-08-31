from app.extensions import db
from app.models.mixins import UUIDPKMixin, TimestampMixin


class ProductImage(db.Model, UUIDPKMixin, TimestampMixin):
    __tablename__ = "product_images"

    product_id = db.Column(db.String(36), db.ForeignKey("products.id"), nullable=False, index=True)
    url = db.Column(db.String(500), nullable=False)
    cloudinary_public_id = db.Column(db.String(255), nullable=True)
    alt_text = db.Column(db.String(255), nullable=True)
    display_order = db.Column(db.Integer, nullable=False, default=0)

    product = db.relationship("Product", back_populates="images")

    def to_dict(self):
        return {
            "id": self.id,
            "url": self.url,
            "alt_text": self.alt_text,
            "display_order": self.display_order,
        }
