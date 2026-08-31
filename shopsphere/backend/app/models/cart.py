from app.extensions import db
from app.models.mixins import UUIDPKMixin, TimestampMixin, generate_uuid


class Cart(db.Model, UUIDPKMixin, TimestampMixin):
    """
    A cart belongs to EITHER a logged-in user OR an anonymous guest token
    (never both) — guest_token is a random ID the frontend stores and sends
    back on every cart request. On login, merge the guest cart into the
    user's cart at the service layer rather than losing it.
    """

    __tablename__ = "carts"

    user_id = db.Column(db.String(36), db.ForeignKey("users.id"), nullable=True, unique=True, index=True)
    guest_token = db.Column(db.String(36), nullable=True, unique=True, index=True, default=None)

    items = db.relationship("CartItem", back_populates="cart", cascade="all, delete-orphan")

    def to_dict(self):
        return {
            "id": self.id,
            "items": [item.to_dict() for item in self.items],
            "subtotal": float(sum(item.line_total for item in self.items)),
        }


class CartItem(db.Model, UUIDPKMixin, TimestampMixin):
    __tablename__ = "cart_items"
    __table_args__ = (db.UniqueConstraint("cart_id", "product_id", name="uq_cart_product"),)

    cart_id = db.Column(db.String(36), db.ForeignKey("carts.id"), nullable=False, index=True)
    product_id = db.Column(db.String(36), db.ForeignKey("products.id"), nullable=False)
    quantity = db.Column(db.Integer, nullable=False, default=1)

    cart = db.relationship("Cart", back_populates="items")
    product = db.relationship("Product")

    @property
    def line_total(self):
        return self.product.effective_price * self.quantity if self.product else 0

    def to_dict(self):
        return {
            "id": self.id,
            "product_id": self.product_id,
            "product_name": self.product.name if self.product else None,
            "unit_price": float(self.product.effective_price) if self.product else 0,
            "quantity": self.quantity,
            "line_total": float(self.line_total),
            "in_stock": self.product.stock_quantity >= self.quantity if self.product else False,
        }
