
from datetime import datetime, timedelta, timezone
from functools import wraps

import jwt
from flask import current_app, request, g

from .response import error_response


def create_access_token(user):
    """Create a signed JWT access token for an authenticated user."""
    now = datetime.now(timezone.utc)

    payload = {
        "sub": str(user["id"]),
        "role": user["role"],
        "iat": now,
        "exp": now + timedelta(hours=1),
    }

    secret = (
        current_app.config.get("JWT_SECRET_KEY")
        or current_app.config["SECRET_KEY"]
    )

    return jwt.encode(payload, secret, algorithm="HS256")


def token_required(view_function):
    """Reject requests without a valid JWT access token."""

    @wraps(view_function)
    def wrapped(*args, **kwargs):
        authorization = request.headers.get("Authorization", "")
        parts = authorization.split()

        if len(parts) != 2 or parts[0].lower() != "bearer":
            return error_response(
                message="Authentication token is required",
                status_code=401,
            )

        secret = (
            current_app.config.get("JWT_SECRET_KEY")
            or current_app.config["SECRET_KEY"]
        )

        try:
            payload = jwt.decode(
                parts[1],
                secret,
                algorithms=["HS256"],
            )
            g.current_user_id = int(payload["sub"])
            g.current_user_role = payload["role"]

        except (jwt.InvalidTokenError, KeyError, TypeError, ValueError):
            return error_response(
                message="Invalid or expired authentication token",
                status_code=401,
            )

        return view_function(*args, **kwargs)

    return wrapped
