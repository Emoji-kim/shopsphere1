from app.api.banners.service import BannerService
from app.api.products.service import ProductService
from app.api.categories.service import CategoryService
from app.api.settings.service import SettingsService


class HomepageService:
    @staticmethod
    def get_layout() -> dict:
        return {
            "business": SettingsService.get_public(),
            "banners": [b.to_dict() for b in BannerService.list_active()],
            "categories": CategoryService.get_tree(),
            "featured_products": [p.to_dict() for p in ProductService.list_featured(limit=12)],
            "new_arrivals": [p.to_dict() for p in ProductService.list_latest(limit=12)],
        }
