from flask import request

from app.utils.exceptions import ValidationError
from app.utils.response import success_response
from app.api.uploads.service import UploadService


def upload_image():
    file_storage = request.files.get("file")
    folder = request.form.get("folder", "shopsphere")
    result = UploadService.upload_image(file_storage, folder=folder)
    return success_response(result, message="Image uploaded.", status_code=201)


def delete_image():
    data = request.get_json(silent=True) or {}
    public_id = data.get("public_id")
    if not public_id:
        raise ValidationError("public_id is required.")
    UploadService.delete_image(public_id)
    return success_response(message="Image deleted.")
