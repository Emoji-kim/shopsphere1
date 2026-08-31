from app.api.uploads.validators import validate_image_file
from app.integrations.cloudinary_service import CloudinaryService


class UploadService:
    @staticmethod
    def upload_image(file_storage, folder="shopsphere") -> dict:
        validate_image_file(file_storage)
        return CloudinaryService.upload(file_storage, folder=folder)

    @staticmethod
    def delete_image(public_id: str) -> bool:
        return CloudinaryService.delete(public_id)
