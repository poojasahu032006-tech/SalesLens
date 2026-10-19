"""
SalesLens Authentication Routes
Endpoint prefix: /api/auth

Provides:
  POST /api/auth/register  - Create a new viewer-role account
  POST /api/auth/login     - Authenticate and receive a JWT
  GET  /api/auth/me        - Return the current authenticated user's profile
"""

import re

from flask import Blueprint, request, g
from werkzeug.security import generate_password_hash, check_password_hash

from ..database.db_utils import execute_one, execute_query, db_cursor
from ..utils.response import api_response, error_response
from ..utils.jwt_utils import generate_access_token
from ..utils.auth_decorator import token_required

auth_bp = Blueprint("auth", __name__, url_prefix="/api/auth")

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def _is_valid_email(value: str) -> bool:
    return bool(EMAIL_RE.match(value))


def _fetch_user_by_id(user_id: int) -> dict | None:
    """Return a safe user dict (no password_hash) for a given id."""
    sql = """
        SELECT id, username, email, role, created_at
        FROM users
        WHERE id = %s
        LIMIT 1
    """
    return execute_one(sql, (user_id,))


def _fetch_user_by_email(email: str) -> dict | None:
    """Return a full user row (including password_hash) by email."""
    sql = """
        SELECT id, username, email, password_hash, role, created_at
        FROM users
        WHERE email = %s
        LIMIT 1
    """
    return execute_one(sql, (email,))


# ---------------------------------------------------------------------------
# POST /api/auth/register
# ---------------------------------------------------------------------------

@auth_bp.route("/register", methods=["POST"])
def register():
    """
    Create a new user account.

    Required JSON body fields:
      - username  (3-50 chars, alphanumeric + underscore)
      - email     (valid e-mail format)
      - password  (min 8 chars)

    The role is always set to 'viewer' regardless of any submitted value.
    Returns the created user profile (no token — user must login separately).
    """
    body = request.get_json(silent=True)

    if not body:
        return error_response("Request body must be valid JSON", status_code=400)

    username = (body.get("username") or "").strip()
    email = (body.get("email") or "").strip().lower()
    password = body.get("password") or ""

    # --- Basic field validation ---
    errors = []
    if not username:
        errors.append("username is required")
    elif not re.match(r"^[a-zA-Z0-9_]{3,50}$", username):
        errors.append("username must be 3-50 characters: letters, digits, underscore only")

    if not email:
        errors.append("email is required")
    elif not _is_valid_email(email):
        errors.append("email must be a valid e-mail address")

    if not password:
        errors.append("password is required")
    elif len(password) < 8:
        errors.append("password must be at least 8 characters")

    if errors:
        return error_response(
            message="Validation failed",
            status_code=422,
            details=errors,
        )

    # --- Duplicate detection ---
    existing = execute_one(
        "SELECT id FROM users WHERE email = %s OR username = %s LIMIT 1",
        (email, username),
    )
    if existing:
        return error_response(
            message="A user with this email or username already exists",
            status_code=409,
        )

    # --- Create the account (role always 'viewer') ---
    password_hash = generate_password_hash(password)
    insert_sql = """
        INSERT INTO users (username, email, password_hash, role)
        VALUES (%s, %s, %s, 'viewer')
    """

    with db_cursor() as cursor:
        cursor.execute(insert_sql, (username, email, password_hash))
        new_id = cursor.lastrowid

    user = _fetch_user_by_id(new_id)

    return api_response(
        data=user,
        message="Account created successfully. Please login to obtain a token.",
        status_code=201,
    )


# ---------------------------------------------------------------------------
# POST /api/auth/login
# ---------------------------------------------------------------------------

@auth_bp.route("/login", methods=["POST"])
def login():
    """
    Authenticate with email + password and receive a JWT access token.

    Required JSON body:
      - email
      - password

    Returns:
      { success, data: { user: {...}, access_token: "..." }, message }
    """
    body = request.get_json(silent=True)

    if not body:
        return error_response("Request body must be valid JSON", status_code=400)

    email = (body.get("email") or "").strip().lower()
    password = body.get("password") or ""

    if not email or not password:
        return error_response("email and password are required", status_code=400)

    user = _fetch_user_by_email(email)

    # Always use constant-time comparison via Werkzeug — never reveal which field was wrong
    if not user or not check_password_hash(user["password_hash"], password):
        return error_response(
            message="Invalid email or password",
            status_code=401,
        )

    token = generate_access_token(
        user_id=user["id"],
        email=user["email"],
        role=user["role"],
    )

    # Return profile without the hash
    profile = {
        "id": user["id"],
        "username": user["username"],
        "email": user["email"],
        "role": user["role"],
        "created_at": user["created_at"],
    }

    return api_response(
        data={"user": profile, "access_token": token},
        message="Login successful",
    )


# ---------------------------------------------------------------------------
# GET /api/auth/me
# ---------------------------------------------------------------------------

@auth_bp.route("/me", methods=["GET"])
@token_required
def me():
    """
    Return the authenticated user's profile.
    Requires a valid Bearer JWT in the Authorization header.
    """
    user = _fetch_user_by_id(g.current_user_id)

    if not user:
        return error_response(
            message="Authenticated user not found in database",
            status_code=404,
        )

    return api_response(data=user, message="Current user profile retrieved successfully")
