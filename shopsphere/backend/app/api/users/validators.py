from app.utils.exceptions import ValidationError
from app.validators.common import is_valid_kenyan_phone, is_strong_password


def validate_profile_update(data: dict):
    if "phone" in data and not is_valid_kenyan_phone(data["phone"]):
        raise ValidationError("Phone number must be a valid Kenyan number (07XXXXXXXX or 254XXXXXXXXX).")


def validate_password_change(new_password: str):
    if not is_strong_password(new_password):
        raise ValidationError("Password must be at least 8 characters and include both letters and numbers.")
