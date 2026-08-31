from app.utils.exceptions import ValidationError


def validate_date_window(starts_at, ends_at):
    if starts_at and ends_at and starts_at >= ends_at:
        raise ValidationError("starts_at must be before ends_at.")
