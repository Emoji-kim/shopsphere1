from flask import request
from flask_jwt_extended import get_jwt_identity

from app.extensions import cache
from app.utils.response import success_response
from app.utils.cache_keys import PUBLIC_SETTINGS_CACHE_KEY
from app.api.settings.schema import UpdateSettingsSchema
from app.api.settings.service import SettingsService

update_schema = UpdateSettingsSchema()


@cache.cached(timeout=300, key_prefix=PUBLIC_SETTINGS_CACHE_KEY)
def get_public_settings():
    return success_response(SettingsService.get_public())


def get_admin_settings():
    return success_response(SettingsService.get_admin())


def update_settings():
    data = update_schema.load(request.get_json(silent=True) or {}, partial=True)
    admin_id = get_jwt_identity()
    result = SettingsService.update(data, admin_id)
    return success_response(result, message="Settings updated.")
