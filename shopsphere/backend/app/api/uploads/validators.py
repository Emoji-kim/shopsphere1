from app.utils.exceptions import ValidationError

ALLOWED_CONTENT_TYPES = {"image/jpeg", "image/png", "image/webp"}
MAX_IMAGE_SIZE_BYTES = 5 * 1024 * 1024  # 5MB


def validate_image_file(file_storage):
    if not file_storage or file_storage.filename == "":
        raise ValidationError("No image file provided.")

    if file_storage.mimetype not in ALLOWED_CONTENT_TYPES:
        raise ValidationError("Image must be JPEG, PNG, or WEBP.")

    file_storage.stream.seek(0, 2)
    size = file_storage.stream.tell()
    file_storage.stream.seek(0)
    if size > MAX_IMAGE_SIZE_BYTES:
        raise ValidationError("Image must be smaller than 5MB.")
