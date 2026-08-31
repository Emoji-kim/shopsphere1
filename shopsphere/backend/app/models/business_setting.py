from app.extensions import db
from app.models.mixins import UUIDPKMixin, TimestampMixin, PortableJSON


class BusinessSetting(db.Model, UUIDPKMixin, TimestampMixin):
    """
    Singleton table — exactly one row. Fetched/created via
    api/settings/repository.py:get_or_create() rather than by a fixed ID,
    so it works the same in every environment without a magic seeded UUID.
    """

    __tablename__ = "business_settings"

    business_name = db.Column(db.String(255), nullable=False, default="ShopSphere")
    logo_url = db.Column(db.String(500), nullable=True)
    phone = db.Column(db.String(20), nullable=True)
    email = db.Column(db.String(255), nullable=True)
    whatsapp_number = db.Column(db.String(20), nullable=True)
    address = db.Column(db.String(500), nullable=True)
    business_hours = db.Column(db.String(255), nullable=True)
    currency = db.Column(db.String(10), nullable=False, default="KES")
    tax_rate_percent = db.Column(db.Numeric(5, 2), nullable=False, default=0)
    default_delivery_fee = db.Column(db.Numeric(10, 2), nullable=False, default=250)
    social_links = db.Column(PortableJSON, nullable=False, default=dict)

    def to_dict(self):
        return {
            "business_name": self.business_name,
            "logo_url": self.logo_url,
            "phone": self.phone,
            "email": self.email,
            "whatsapp_number": self.whatsapp_number,
            "address": self.address,
            "business_hours": self.business_hours,
            "currency": self.currency,
            "tax_rate_percent": float(self.tax_rate_percent),
            "default_delivery_fee": float(self.default_delivery_fee),
            "social_links": self.social_links or {},
        }
