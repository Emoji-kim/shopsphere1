from app.utils.exceptions import ValidationError
from app.validators.common import is_valid_kenyan_phone, is_strong_password


def validate_registration_business_rules(data: dict):
    if not is_valid_kenyan_phone(data["phone"]):
        raise ValidationError("Phone number must be a valid Kenyan number (07XXXXXXXX or 254XXXXXXXXX).")
    if not is_strong_password(data["password"]):
        raise ValidationError("Password must be at least 8 characters and include both letters and numbers.")


def validate_new_password(password: str):
    if not is_strong_password(password):
        raise ValidationError("Password must be at least 8 characters and include both letters and numbers.")
