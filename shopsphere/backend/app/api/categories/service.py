from app.utils.exceptions import NotFoundError, ValidationError
from app.utils.slug import slugify
from app.utils.cache_keys import invalidate_storefront_cache
from app.models.category import Category
from app.api.categories.repository import CategoryRepository
from app.api.categories.validators import validate_attribute_schema_keys_unique, validate_not_own_parent


class CategoryService:
    @staticmethod
    def get_tree() -> list:
        return [c.to_dict(include_children=True) for c in CategoryRepository.list_top_level()]

    @staticmethod
    def get_by_slug(slug: str) -> Category:
        category = CategoryRepository.get_by_slug(slug)
        if not category:
            raise NotFoundError(f"Category '{slug}' not found.")
        return category

    @staticmethod
    def list_all_admin() -> list:
        return CategoryRepository.list_all()

    @staticmethod
    def create(data: dict) -> Category:
        name = data.get("name")
        if not name:
            raise ValidationError("Category name is required.")

        slug = data.get("slug") or slugify(name)
        if CategoryRepository.get_by_slug(slug):
            raise ValidationError(f"Slug '{slug}' is already in use.")

        attribute_schema = data.get("attribute_schema", [])
        validate_attribute_schema_keys_unique(attribute_schema)

        if data.get("parent_id") and not CategoryRepository.get_by_id(data["parent_id"]):
            raise NotFoundError("Parent category not found.")

        category = Category(
            name=name,
            slug=slug,
            parent_id=data.get("parent_id"),
            image_url=data.get("image_url"),
            display_order=data.get("display_order", 0),
            attribute_schema=attribute_schema,
            seo_title=data.get("seo_title"),
            seo_description=data.get("seo_description"),
        )
        created = CategoryRepository.create(category)
        invalidate_storefront_cache()
        return created

    @staticmethod
    def update(category_id: str, data: dict) -> Category:
        category = CategoryRepository.get_by_id(category_id)
        if not category:
            raise NotFoundError("Category not found.")

        if "attribute_schema" in data:
            validate_attribute_schema_keys_unique(data["attribute_schema"])

        if "parent_id" in data:
            validate_not_own_parent(category_id, data["parent_id"])
            if data["parent_id"] and not CategoryRepository.get_by_id(data["parent_id"]):
                raise NotFoundError("Parent category not found.")

        if "slug" in data and data["slug"] != category.slug:
            if CategoryRepository.get_by_slug(data["slug"]):
                raise ValidationError(f"Slug '{data['slug']}' is already in use.")

        allowed = {
            "name", "slug", "parent_id", "image_url", "display_order",
            "attribute_schema", "seo_title", "seo_description", "is_active",
        }
        updates = {k: v for k, v in data.items() if k in allowed}
        updated = CategoryRepository.update(category, **updates)
        invalidate_storefront_cache()
        return updated

    @staticmethod
    def delete(category_id: str):
        category = CategoryRepository.get_by_id(category_id)
        if not category:
            raise NotFoundError("Category not found.")
        if category.products.count() > 0:
            raise ValidationError(
                "Cannot delete a category that still has products. Reassign or archive them first."
            )
        category.soft_delete()
        from app.extensions import db

        db.session.commit()
        invalidate_storefront_cache()

    @staticmethod
    def reorder(items: list):
        for item in items:
            category = CategoryRepository.get_by_id(item["id"])
            if not category:
                raise NotFoundError(f"Category {item['id']} not found.")
            category.display_order = item["display_order"]
        from app.extensions import db

        db.session.commit()
        invalidate_storefront_cache()

    @staticmethod
    def validate_product_attributes(category: Category, attributes: dict) -> dict:
        """
        Checks submitted product `attributes` against this category's
        attribute_schema. Unknown keys are dropped; missing required keys
        raise. Deliberately a service-layer concern, not a DB constraint,
        since the schema itself is admin-editable data.
        """
        schema = category.attribute_schema or []
        if not schema:
            return attributes or {}

        cleaned = {}
        for field in schema:
            key = field["key"]
            value = (attributes or {}).get(key)
            if value is None:
                if field.get("required"):
                    raise ValidationError(f"Missing required attribute '{field.get('label', key)}'.")
                continue
            cleaned[key] = value
        return cleaned
