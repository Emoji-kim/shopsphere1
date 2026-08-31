from app.extensions import db
from app.utils.exceptions import NotFoundError, ValidationError
from app.utils.cache_keys import invalidate_storefront_cache
from app.models.banner import Banner
from app.api.banners.repository import BannerRepository
from app.api.banners.validators import validate_date_window


class BannerService:
    @staticmethod
    def list_active() -> list:
        return BannerRepository.list_active()

    @staticmethod
    def list_all_admin() -> list:
        return BannerRepository.list_all()

    @staticmethod
    def create(data: dict) -> Banner:
        if not data.get("title") or not data.get("image_url"):
            raise ValidationError("title and image_url are required.")
        validate_date_window(data.get("starts_at"), data.get("ends_at"))

        banner = Banner(
            title=data["title"],
            subtitle=data.get("subtitle"),
            image_url=data["image_url"],
            link_url=data.get("link_url"),
            display_order=data.get("display_order", 0),
            is_active=data.get("is_active", True),
            starts_at=data.get("starts_at"),
            ends_at=data.get("ends_at"),
        )
        created = BannerRepository.create(banner)
        invalidate_storefront_cache()
        return created

    @staticmethod
    def update(banner_id: str, data: dict) -> Banner:
        banner = BannerRepository.get_by_id(banner_id)
        if not banner:
            raise NotFoundError("Banner not found.")

        starts_at = data.get("starts_at", banner.starts_at)
        ends_at = data.get("ends_at", banner.ends_at)
        validate_date_window(starts_at, ends_at)

        allowed = {"title", "subtitle", "image_url", "link_url", "display_order", "is_active", "starts_at", "ends_at"}
        updates = {k: v for k, v in data.items() if k in allowed}
        updated = BannerRepository.update(banner, **updates)
        invalidate_storefront_cache()
        return updated

    @staticmethod
    def delete(banner_id: str):
        banner = BannerRepository.get_by_id(banner_id)
        if not banner:
            raise NotFoundError("Banner not found.")
        BannerRepository.delete(banner)
        invalidate_storefront_cache()

    @staticmethod
    def reorder(items: list):
        for item in items:
            banner = BannerRepository.get_by_id(item["id"])
            if not banner:
                raise NotFoundError(f"Banner {item['id']} not found.")
            banner.display_order = item["display_order"]
        db.session.commit()
        invalidate_storefront_cache()
