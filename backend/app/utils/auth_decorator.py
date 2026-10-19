"""
SalesLens Authentication Decorator
Protects API endpoints using JWT access tokens.
"""

from functools import wraps

import jwt
from flask import request, g, current_app

from .jwt_utils import decode_access_token
from .response import error_response


def token_required(view_function):
    """Require a valid Bearer JWT before executing a route."""

    @wraps(view_function)
    def decorated(*args, **kwargs):
        auth_header = request.headers.get("Authorization", "")

        if not auth_header.startswith("Bearer "):
            return error_response(
                message="Authentication token is required",
                status_code=401,
            )

        token = auth_header.split(" ", 1)[1].strip()

        if not token:
            return error_response(
                message="Authentication token is required",
                status_code=401,
            )

        try:
            payload = decode_access_token(token)
            g.current_user_id = int(payload["sub"])
            g.current_user_email = payload.get("email")
            g.current_user_role = payload.get("role")

        except (jwt.InvalidTokenError, ValueError, TypeError, KeyError):
            return error_response(
                message="Invalid or expired authentication token",
                status_code=401,
            )

        return view_function(*args, **kwargs)

    return decorated

def roles_required(*allowed_roles):
    """Allow access only to users with specified roles."""

    def decorator(view_function):
        @wraps(view_function)
        def decorated(*args, **kwargs):
            user_role = getattr(g, "current_user_role", None)

            if user_role not in allowed_roles:
                return error_response(
                    message="You do not have permission to perform this action",
                    status_code=403,
                )

            return view_function(*args, **kwargs)

        return decorated

    return decorator
