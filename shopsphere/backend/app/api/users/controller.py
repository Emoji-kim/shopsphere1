from flask import request
from flask_jwt_extended import get_jwt_identity

from app.utils.response import success_response
from app.api.users.schema import UpdateProfileSchema, ChangePasswordSchema
from app.api.users.service import UserService

update_profile_schema = UpdateProfileSchema()
change_password_schema = ChangePasswordSchema()


def get_me():
    user_id = get_jwt_identity()
    profile = UserService.get_profile(user_id)
    return success_response(profile)


def update_me():
    user_id = get_jwt_identity()
    data = update_profile_schema.load(request.get_json(silent=True) or {}, partial=True)
    profile = UserService.update_profile(user_id, data)
    return success_response(profile, message="Profile updated.")


def change_password():
    user_id = get_jwt_identity()
    data = change_password_schema.load(request.get_json(silent=True) or {})
    UserService.change_password(user_id, data["current_password"], data["new_password"])
    return success_response(message="Password changed successfully.")
