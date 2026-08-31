from app.utils.exceptions import NotFoundError, ValidationError
from app.utils.slug import slugify
from app.utils.cache_keys import invalidate_storefront_cache
from app.models.product import Product, ProductStatus
from app.api.products.repository import ProductRepository
from app.api.products.validators import validate_discount_below_price
from app.repositories.category_repository import CategoryRepository
from app.api.categories.service import CategoryService


class ProductService:
    @staticmethod
    def get_public_by_slug(slug: str) -> Product:
        product = ProductRepository.get_by_slug(slug)
        if not product or product.status != ProductStatus.PUBLISHED:
            raise NotFoundError(f"Product '{slug}' not found.")
        return product

    @staticmethod
    def list_public(filters: dict):
        return ProductRepository.list_published(
            category_slug=filters.get("category"),
            search=filters.get("search"),
            min_price=filters.get("min_price"),
            max_price=filters.get("max_price"),
            brand=filters.get("brand"),
            sort=filters.get("sort", "newest"),
            page=filters.get("page", 1),
            per_page=filters.get("per_page", 20),
        )

    @staticmethod
    def list_featured(limit=12):
        return ProductRepository.list_featured(limit=limit)

    @staticmethod
    def list_latest(limit=12):
        return ProductRepository.list_latest(limit=limit)

    @staticmethod
    def list_related(slug: str, limit=8):
        product = ProductService.get_public_by_slug(slug)
        return ProductRepository.list_related(product, limit=limit)

    @staticmethod
    def list_admin(filters: dict):
        return ProductRepository.list_all_admin(
            status=filters.get("status"),
            category_id=filters.get("category_id"),
            page=filters.get("page", 1),
            per_page=filters.get("per_page", 20),
        )

    @staticmethod
    def get_admin_by_id(product_id: str) -> Product:
        product = ProductRepository.get_by_id(product_id)
        if not product:
            raise NotFoundError("Product not found.")
        return product

    @staticmethod
    def create(data: dict) -> Product:
        required = ["name", "price", "sku", "category_id"]
        missing = [f for f in required if not data.get(f)]
        if missing:
            raise ValidationError(f"Missing required fields: {', '.join(missing)}")

        category = CategoryRepository.get_by_id(data["category_id"])
        if not category:
            raise NotFoundError("Category not found.")

        if ProductRepository.get_by_sku(data["sku"]):
            raise ValidationError(f"SKU '{data['sku']}' is already in use.")

        validate_discount_below_price(data["price"], data.get("discount_price"))

        slug = data.get("slug") or slugify(data["name"])
        if ProductRepository.get_by_slug(slug):
            slug = f"{slug}-{data['sku'].lower()}"

        clean_attributes = CategoryService.validate_product_attributes(category, data.get("attributes", {}))

        product = Product(
            name=data["name"],
            slug=slug,
            description=data.get("description"),
            short_description=data.get("short_description"),
            price=data["price"],
            discount_price=data.get("discount_price"),
            sku=data["sku"],
            brand=data.get("brand"),
            stock_quantity=data.get("stock_quantity", 0),
            low_stock_threshold=data.get("low_stock_threshold"),
            category_id=category.id,
            attributes=clean_attributes,
            main_image_url=data.get("main_image_url"),
            status=ProductStatus(data.get("status", "draft")),
            is_featured=data.get("is_featured", False),
            seo_title=data.get("seo_title"),
            seo_description=data.get("seo_description"),
            meta_keywords=data.get("meta_keywords"),
            alt_text=data.get("alt_text"),
        )
        created = ProductRepository.create(product)
        invalidate_storefront_cache()
        return created

    @staticmethod
    def update(product_id: str, data: dict) -> Product:
        product = ProductService.get_admin_by_id(product_id)

        if "sku" in data and data["sku"] != product.sku:
            if ProductRepository.get_by_sku(data["sku"]):
                raise ValidationError(f"SKU '{data['sku']}' is already in use.")

        new_price = data.get("price", product.price)
        new_discount = data.get("discount_price", product.discount_price)
        validate_discount_below_price(new_price, new_discount)

        if "attributes" in data:
            category = product.category
            if "category_id" in data:
                category = CategoryRepository.get_by_id(data["category_id"])
                if not category:
                    raise NotFoundError("Category not found.")
            data["attributes"] = CategoryService.validate_product_attributes(category, data["attributes"])

        if "status" in data:
            data["status"] = ProductStatus(data["status"])

        allowed = {
            "name", "slug", "description", "short_description", "price", "discount_price",
            "sku", "brand", "stock_quantity", "low_stock_threshold", "category_id",
            "attributes", "main_image_url", "status", "is_featured",
            "seo_title", "seo_description", "meta_keywords", "alt_text",
        }
        updates = {k: v for k, v in data.items() if k in allowed}
        updated = ProductRepository.update(product, **updates)
        invalidate_storefront_cache()
        return updated

    @staticmethod
    def delete(product_id: str):
        product = ProductService.get_admin_by_id(product_id)
        product.soft_delete()
        from app.extensions import db

        db.session.commit()
        invalidate_storefront_cache()

    @staticmethod
    def archive(product_id: str) -> Product:
        product = ProductService.get_admin_by_id(product_id)
        updated = ProductRepository.update(product, status=ProductStatus.ARCHIVED)
        invalidate_storefront_cache()
        return updated

    @staticmethod
    def publish(product_id: str) -> Product:
        product = ProductService.get_admin_by_id(product_id)
        updated = ProductRepository.update(product, status=ProductStatus.PUBLISHED)
        invalidate_storefront_cache()
        return updated
