from flask import request
from flask_jwt_extended import get_jwt, get_jwt_identity

from app.utils.response import success_response
from app.api.auth.schema import RegisterSchema, LoginSchema, ForgotPasswordSchema, ResetPasswordSchema
from app.api.auth.service import AuthService

register_schema = RegisterSchema()
login_schema = LoginSchema()
forgot_password_schema = ForgotPasswordSchema()
reset_password_schema = ResetPasswordSchema()


def register():
    data = register_schema.load(request.get_json(silent=True) or {})
    result = AuthService.register(data)
    return success_response(result, message="Account created.", status_code=201)


def login():
    data = login_schema.load(request.get_json(silent=True) or {})
    result = AuthService.login(data["email"], data["password"])
    return success_response(result, message="Logged in successfully.")


def logout():
    jti = get_jwt()["jti"]
    body = request.get_json(silent=True) or {}
    AuthService.logout(jti, refresh_token=body.get("refresh_token"))
    return success_response(message="Logged out successfully.")


def refresh():
    user_id = get_jwt_identity()
    role = get_jwt().get("role")
    result = AuthService.refresh(user_id, role)
    return success_response(result, message="Token refreshed.")


def forgot_password():
    data = forgot_password_schema.load(request.get_json(silent=True) or {})
    AuthService.forgot_password(data["email"])
    # Same message whether or not the account exists — don't leak enumeration info.
    return success_response(message="If that email exists, a reset link has been sent.")


def reset_password():
    data = reset_password_schema.load(request.get_json(silent=True) or {})
    AuthService.reset_password(data["token"], data["new_password"])
    return success_response(message="Password has been reset. You can now log in.")
