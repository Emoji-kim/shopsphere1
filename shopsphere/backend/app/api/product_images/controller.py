from flask import request

from app.utils.response import success_response
from app.api.product_images.schema import AddProductImageMetaSchema, ReorderImagesSchema
from app.api.product_images.service import ProductImageService

meta_schema = AddProductImageMetaSchema()
reorder_schema = ReorderImagesSchema()


def list_images(product_id):
    images = ProductImageService.list_for_product(product_id)
    return success_response([img.to_dict() for img in images])


def add_image(product_id):
    meta = meta_schema.load(request.form.to_dict() or {})
    file_storage = request.files.get("file")
    image = ProductImageService.add_image(
        product_id,
        file_storage,
        alt_text=meta.get("alt_text"),
        is_main=meta.get("is_main", False),
        display_order=meta.get("display_order", 0),
    )
    return success_response(image.to_dict(), message="Image added.", status_code=201)


def delete_image(image_id):
    ProductImageService.delete_image(image_id)
    return success_response(message="Image deleted.")


def reorder_images(product_id):
    data = reorder_schema.load(request.get_json(silent=True) or {})
    ProductImageService.reorder(product_id, data["items"])
    return success_response(message="Images reordered.")
