from app.extensions import db
from app.seed import get_or_create_business_settings


class SettingsRepository:
    @staticmethod
    def get():
        return get_or_create_business_settings()

    @staticmethod
    def update(settings, **fields):
        for key, value in fields.items():
            setattr(settings, key, value)
        db.session.commit()
        return settings
