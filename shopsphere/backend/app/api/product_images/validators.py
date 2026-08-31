from app.utils.exceptions import ValidationError

MAX_GALLERY_IMAGES_PER_PRODUCT = 12


def validate_gallery_not_full(current_count: int):
    if current_count >= MAX_GALLERY_IMAGES_PER_PRODUCT:
        raise ValidationError(f"A product can have at most {MAX_GALLERY_IMAGES_PER_PRODUCT} gallery images.")
