from app.extensions import db
from app.utils.exceptions import NotFoundError
from app.models.product_image import ProductImage
from app.api.product_images.repository import ProductImageRepository
from app.api.product_images.validators import validate_gallery_not_full
from app.api.uploads.service import UploadService
from app.repositories.product_repository import ProductRepository


class ProductImageService:
    @staticmethod
    def list_for_product(product_id: str) -> list:
        return ProductImageRepository.list_for_product(product_id)

    @staticmethod
    def add_image(product_id: str, file_storage, alt_text=None, is_main=False, display_order=0) -> ProductImage:
        product = ProductRepository.get_by_id(product_id)
        if not product:
            raise NotFoundError("Product not found.")

        existing = ProductImageRepository.list_for_product(product_id)
        validate_gallery_not_full(len(existing))

        upload_result = UploadService.upload_image(file_storage, folder=f"shopsphere/products/{product_id}")

        image = ProductImage(
            product_id=product_id,
            url=upload_result["url"],
            cloudinary_public_id=upload_result["public_id"],
            alt_text=alt_text,
            display_order=display_order,
        )
        ProductImageRepository.create(image)

        if is_main:
            ProductRepository.update(product, main_image_url=image.url)

        return image

    @staticmethod
    def delete_image(image_id: str):
        image = ProductImageRepository.get_by_id(image_id)
        if not image:
            raise NotFoundError("Image not found.")

        product = ProductRepository.get_by_id(image.product_id)
        was_main = product and product.main_image_url == image.url

        from app.integrations.cloudinary_service import CloudinaryService

        CloudinaryService.delete(image.cloudinary_public_id)
        ProductImageRepository.delete(image)

        if was_main:
            remaining = ProductImageRepository.list_for_product(image.product_id)
            ProductRepository.update(product, main_image_url=remaining[0].url if remaining else None)

    @staticmethod
    def reorder(product_id: str, items: list):
        for item in items:
            image = ProductImageRepository.get_by_id(item["id"])
            if not image or image.product_id != product_id:
                raise NotFoundError(f"Image {item['id']} not found for this product.")
            image.display_order = item["display_order"]
        db.session.commit()
