import pytest

from app.api.users.service import UserService
from app.utils.exceptions import ValidationError, AuthenticationError


def test_update_profile_normalizes_phone(app, admin_user):
    result = UserService.update_profile(admin_user.id, {"phone": "0700111222"})
    assert result["phone"] == "254700111222"


def test_update_profile_rejects_phone_in_use_by_another_user(app, admin_user):
    from app.models.user import User, UserRole
    from app.extensions import db

    other = User(name="Other", email="other@example.com", phone="254700999888", role=UserRole.CUSTOMER)
    other.set_password("Passw0rd123")
    db.session.add(other)
    db.session.commit()

    with pytest.raises(ValidationError):
        UserService.update_profile(admin_user.id, {"phone": "0700999888"})


def test_change_password_rejects_wrong_current_password(app, admin_user):
    with pytest.raises(AuthenticationError):
        UserService.change_password(admin_user.id, "wrong-password", "NewPassw0rd1")
