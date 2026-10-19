"""
SalesLens JWT Utility
Creates and verifies JSON Web Tokens.
"""

from datetime import datetime, timedelta, timezone

import jwt
from flask import current_app


def generate_access_token(user_id, email, role):
    """Generate a JWT access token for an authenticated user."""
    now = datetime.now(timezone.utc)

    payload = {
        "sub": str(user_id),
        "email": email,
        "role": role,
        "iat": now,
        "exp": now + timedelta(
            hours=current_app.config["JWT_EXPIRATION_HOURS"]
        ),
    }

    return jwt.encode(
        payload,
        current_app.config["JWT_SECRET_KEY"],
        algorithm=current_app.config["JWT_ALGORITHM"],
    )


def decode_access_token(token):
    """Verify a JWT and return its payload."""
    return jwt.decode(
        token,
        current_app.config["JWT_SECRET_KEY"],
        algorithms=[current_app.config["JWT_ALGORITHM"]],
        options={"require": ["exp", "iat", "sub"]},
    )
