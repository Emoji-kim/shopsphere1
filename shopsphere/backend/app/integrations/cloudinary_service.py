import logging
import uuid

import cloudinary
import cloudinary.uploader
from flask import current_app

app_logger = logging.getLogger("shopsphere.app")


class CloudinaryService:
    """
    Same pattern as EmailService: fully real Cloudinary wiring, but if
    CLOUDINARY_CLOUD_NAME isn't configured, upload/delete are stubbed with a
    log line instead of a network call — so product_images and uploads are
    fully testable before you have real credentials, and nothing needs to
    change at the call sites once you add them to .env.
    """

    @staticmethod
    def _configured() -> bool:
        return bool(current_app.config.get("CLOUDINARY_CLOUD_NAME"))

    @staticmethod
    def _ensure_config():
        cloudinary.config(
            cloud_name=current_app.config["CLOUDINARY_CLOUD_NAME"],
            api_key=current_app.config["CLOUDINARY_API_KEY"],
            api_secret=current_app.config["CLOUDINARY_API_SECRET"],
            secure=True,
        )

    @staticmethod
    def upload(file_storage, folder="shopsphere") -> dict:
        if not CloudinaryService._configured():
            fake_id = f"stub/{uuid.uuid4()}"
            app_logger.info("[CloudinaryService] (not configured, stub upload) folder=%s", folder)
            return {"url": f"https://stub.cloudinary.local/{fake_id}.jpg", "public_id": fake_id}

        CloudinaryService._ensure_config()
        result = cloudinary.uploader.upload(file_storage, folder=folder)
        return {"url": result["secure_url"], "public_id": result["public_id"]}

    @staticmethod
    def delete(public_id: str) -> bool:
        if not public_id:
            return True
        if public_id.startswith("stub/") or not CloudinaryService._configured():
            app_logger.info("[CloudinaryService] (stub/not configured) skipping delete of %s", public_id)
            return True

        CloudinaryService._ensure_config()
        result = cloudinary.uploader.destroy(public_id)
        return result.get("result") == "ok"
