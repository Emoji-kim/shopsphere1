from app.api.settings.repository import SettingsRepository
from app.logging.audit import record_activity
from app.utils.cache_keys import invalidate_storefront_cache


class SettingsService:
    @staticmethod
    def get_public() -> dict:
        settings = SettingsRepository.get()
        full = settings.to_dict()
        # Deliberately not exposing tax_rate_percent/default_delivery_fee
        # publicly — those are operational figures, not storefront content.
        return {
            "business_name": full["business_name"],
            "logo_url": full["logo_url"],
            "phone": full["phone"],
            "whatsapp_number": full["whatsapp_number"],
            "business_hours": full["business_hours"],
            "currency": full["currency"],
            "social_links": full["social_links"],
        }

    @staticmethod
    def get_admin() -> dict:
        return SettingsRepository.get().to_dict()

    @staticmethod
    def update(data: dict, admin_user_id: str) -> dict:
        settings = SettingsRepository.get()
        allowed = {
            "business_name", "logo_url", "phone", "email", "whatsapp_number", "address",
            "business_hours", "currency", "tax_rate_percent", "default_delivery_fee", "social_links",
        }
        updates = {k: v for k, v in data.items() if k in allowed}
        settings = SettingsRepository.update(settings, **updates)

        record_activity(admin_user_id, "settings.updated", target_type="business_settings", details=updates)
        invalidate_storefront_cache()
        return settings.to_dict()
