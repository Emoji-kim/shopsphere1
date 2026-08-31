from app.utils.exceptions import ValidationError


def validate_attribute_schema_keys_unique(attribute_schema: list):
    keys = [field["key"] for field in attribute_schema or []]
    if len(keys) != len(set(keys)):
        raise ValidationError("attribute_schema keys must be unique within a category.")


def validate_not_own_parent(category_id: str, parent_id: str):
    if parent_id and category_id and parent_id == category_id:
        raise ValidationError("A category cannot be its own parent.")
