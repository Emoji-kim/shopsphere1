from functools import wraps

from flask_jwt_extended import verify_jwt_in_request, get_jwt

from app.utils.exceptions import AuthorizationError
from app.permissions.roles import Roles


def permission_required(*roles):
    """Generic role gate. Usage: @permission_required(Roles.ADMIN, Roles.CUSTOMER)"""

    def decorator(fn):
        @wraps(fn)
        def wrapper(*args, **kwargs):
            verify_jwt_in_request()
            claims = get_jwt()
            if claims.get("role") not in roles:
                raise AuthorizationError("You do not have permission to perform this action.")
            return fn(*args, **kwargs)

        return wrapper

    return decorator


admin_required = permission_required(Roles.ADMIN)
customer_required = permission_required(Roles.CUSTOMER)
