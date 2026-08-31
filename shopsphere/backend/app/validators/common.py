import re

PHONE_RE = re.compile(r"^(?:254|0)\d{9}$")


def is_valid_kenyan_phone(phone: str) -> bool:
    if not phone:
        return False
    cleaned = phone.strip().replace(" ", "").replace("+", "")
    return bool(PHONE_RE.match(cleaned))


def normalize_kenyan_phone(phone: str) -> str:
    cleaned = phone.strip().replace(" ", "").replace("+", "")
    if cleaned.startswith("0"):
        cleaned = "254" + cleaned[1:]
    return cleaned


def is_strong_password(password: str) -> bool:
    if not password or len(password) < 8:
        return False
    has_letter = any(c.isalpha() for c in password)
    has_digit = any(c.isdigit() for c in password)
    return has_letter and has_digit
