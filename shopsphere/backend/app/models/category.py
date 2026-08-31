from app.extensions import db
from app.models.mixins import UUIDPKMixin, TimestampMixin, SoftDeleteMixin, PortableJSON


class Category(db.Model, UUIDPKMixin, TimestampMixin, SoftDeleteMixin):
    """
    attribute_schema defines what extra fields products in this category
    expect, e.g. for "Phones":
        [{"key": "ram_gb", "label": "RAM (GB)", "type": "number", "required": true}]
    This lets one Product model serve every category without a migration
    per category — validated in api/products/service.py, not the DB layer.
    """

    __tablename__ = "categories"

    name = db.Column(db.String(120), nullable=False)
    slug = db.Column(db.String(140), unique=True, nullable=False, index=True)
    parent_id = db.Column(db.String(36), db.ForeignKey("categories.id"), nullable=True)
    image_url = db.Column(db.String(500), nullable=True)
    display_order = db.Column(db.Integer, nullable=False, default=0)

    attribute_schema = db.Column(PortableJSON, nullable=False, default=list)

    seo_title = db.Column(db.String(255), nullable=True)
    seo_description = db.Column(db.String(500), nullable=True)
    is_active = db.Column(db.Boolean, nullable=False, default=True)

    children = db.relationship(
        "Category", backref=db.backref("parent", remote_side="Category.id"), cascade="all, delete-orphan",
        single_parent=True,
    )
    products = db.relationship("Product", back_populates="category", lazy="dynamic")

    def to_dict(self, include_children=False):
        data = {
            "id": self.id,
            "name": self.name,
            "slug": self.slug,
            "parent_id": self.parent_id,
            "image_url": self.image_url,
            "display_order": self.display_order,
            "attribute_schema": self.attribute_schema or [],
            "seo_title": self.seo_title,
            "seo_description": self.seo_description,
            "is_active": self.is_active,
        }
        if include_children:
            data["children"] = [c.to_dict(include_children=True) for c in self.children]
        return data
