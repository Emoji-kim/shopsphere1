from app.utils.exceptions import NotFoundError, AuthenticationError, ValidationError
from app.api.users.repository import UserRepository
from app.api.users.validators import validate_profile_update, validate_password_change
from app.validators.common import normalize_kenyan_phone


class UserService:
    @staticmethod
    def get_profile(user_id: str) -> dict:
        user = UserRepository.get_by_id(user_id)
        if not user:
            raise NotFoundError("User not found.")
        return user.to_dict()

    @staticmethod
    def update_profile(user_id: str, data: dict) -> dict:
        validate_profile_update(data)

        user = UserRepository.get_by_id(user_id)
        if not user:
            raise NotFoundError("User not found.")

        if "phone" in data:
            data["phone"] = normalize_kenyan_phone(data["phone"])
            if data["phone"] != user.phone and UserRepository.get_by_phone(data["phone"]):
                raise ValidationError("This phone number is already in use.")

        allowed = {"name", "phone"}
        updates = {k: v for k, v in data.items() if k in allowed}
        UserRepository.update(user, **updates)
        return user.to_dict()

    @staticmethod
    def change_password(user_id: str, current_password: str, new_password: str):
        validate_password_change(new_password)

        user = UserRepository.get_by_id(user_id)
        if not user:
            raise NotFoundError("User not found.")
        if not user.check_password(current_password):
            raise AuthenticationError("Current password is incorrect.")

        user.set_password(new_password)
        UserRepository.update(user)
