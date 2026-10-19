
"""
SalesLens Authentication API Tests.

Tests:
- POST /api/auth/register
- POST /api/auth/login
- GET /api/auth/me

Note:
These tests use the configured database. They create a uniquely
named test user and attempt to remove only that user in finally.
"""

import sys
import uuid
from pathlib import Path

BACKEND_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BACKEND_DIR))

from app import create_app
from app.database.db_utils import db_cursor


def make_unique_user():
    """Generate unique credentials for this test run."""
    uid = uuid.uuid4().hex
    return {
        "username": f"test_{uid}",
        "email": f"test_{uid}@saleslens.test",
        "password": "Test@12345",
    }


def cleanup_user(app, email):
    """Delete only the uniquely identified test user."""
    with app.app_context():
        with db_cursor() as cursor:
            cursor.execute(
                "DELETE FROM users WHERE email = %s",
                (email,),
            )


def check(label, condition, detail=""):
    status = "[PASS]" if condition else "[FAIL]"
    print(f"  {status} {label}")
    if detail:
        print(f"        {detail}")
    return bool(condition)


def run_tests():
    print("=" * 65)
    print("SalesLens Authentication API Tests")
    print("=" * 65)

    app = create_app("testing")
    client = app.test_client()
    user = make_unique_user()

    passed = 0
    total = 0

    try:
        # 1. Register a new user
        total += 1
        print(f"\n[{total}] Register valid user")

        res = client.post("/api/auth/register", json=user)
        body = res.get_json() or {}
        data = body.get("data") or {}

        ok = (
            res.status_code == 201
            and body.get("success") is True
            and data.get("email") == user["email"]
            and data.get("role") == "viewer"
            and "password_hash" not in data
        )

        if check("Valid registration", ok, f"HTTP {res.status_code}"):
            passed += 1

        # 2. Duplicate registration
        total += 1
        print(f"\n[{total}] Register duplicate email")

        res = client.post("/api/auth/register", json=user)
        body = res.get_json() or {}
        ok = res.status_code == 409 and body.get("success") is False

        if check("Duplicate email rejected", ok, f"HTTP {res.status_code}"):
            passed += 1

        # 3. Missing required fields
        total += 1
        print(f"\n[{total}] Register with missing password")

        res = client.post(
            "/api/auth/register",
            json={
                "username": f"missing_{uuid.uuid4().hex}",
                "email": f"missing_{uuid.uuid4().hex}@saleslens.test",
            },
        )
        body = res.get_json() or {}
        ok = res.status_code == 422 and body.get("success") is False

        if check("Missing password rejected", ok, f"HTTP {res.status_code}"):
            passed += 1

        # 4. Weak password
        total += 1
        print(f"\n[{total}] Register with weak password")

        weak_id = uuid.uuid4().hex
        res = client.post(
            "/api/auth/register",
            json={
                "username": f"weak_{weak_id}",
                "email": f"weak_{weak_id}@saleslens.test",
                "password": "abc",
            },
        )
        body = res.get_json() or {}
        ok = res.status_code == 422 and body.get("success") is False

        if check("Weak password rejected", ok, f"HTTP {res.status_code}"):
            passed += 1

        # 5. Login with correct credentials
        total += 1
        print(f"\n[{total}] Login with correct credentials")

        res = client.post(
            "/api/auth/login",
            json={
                "email": user["email"],
                "password": user["password"],
            },
        )
        body = res.get_json() or {}
        data = body.get("data") or {}
        token = data.get("access_token")

        ok = (
            res.status_code == 200
            and body.get("success") is True
            and isinstance(token, str)
            and len(token) > 20
            and "password_hash" not in data
        )

        if check("Login returns access token", ok, f"HTTP {res.status_code}"):
            passed += 1

        # 6. Login with wrong password
        total += 1
        print(f"\n[{total}] Login with wrong password")

        res = client.post(
            "/api/auth/login",
            json={
                "email": user["email"],
                "password": "WrongPassword!123",
            },
        )
        body = res.get_json() or {}
        ok = res.status_code == 401 and body.get("success") is False

        if check("Wrong password rejected", ok, f"HTTP {res.status_code}"):
            passed += 1

        # 7. Login with unknown email
        total += 1
        print(f"\n[{total}] Login with unknown email")

        res = client.post(
            "/api/auth/login",
            json={
                "email": f"unknown_{uuid.uuid4().hex}@saleslens.test",
                "password": "Anything!123",
            },
        )
        body = res.get_json() or {}
        ok = res.status_code == 401 and body.get("success") is False

        if check("Unknown email rejected", ok, f"HTTP {res.status_code}"):
            passed += 1

        # 8. Get profile using a valid token
        total += 1
        print(f"\n[{total}] Get profile with valid token")

        if token:
            res = client.get(
                "/api/auth/me",
                headers={"Authorization": f"Bearer {token}"},
            )
            body = res.get_json() or {}
            data = body.get("data") or {}

            ok = (
                res.status_code == 200
                and body.get("success") is True
                and data.get("email") == user["email"]
                and "password_hash" not in data
            )
        else:
            res = None
            ok = False

        status = f"HTTP {res.status_code}" if res is not None else "No token"
        if check("Valid token returns user profile", ok, status):
            passed += 1

        # 9. Get profile without a token
        total += 1
        print(f"\n[{total}] Get profile without token")

        res = client.get("/api/auth/me")
        body = res.get_json() or {}
        ok = res.status_code == 401 and body.get("success") is False

        if check("Missing token rejected", ok, f"HTTP {res.status_code}"):
            passed += 1

        # 10. Get profile with malformed token
        total += 1
        print(f"\n[{total}] Get profile with malformed token")

        res = client.get(
            "/api/auth/me",
            headers={
                "Authorization": "Bearer invalid.token.value",
            },
        )
        body = res.get_json() or {}
        ok = res.status_code == 401 and body.get("success") is False

        if check("Malformed token rejected", ok, f"HTTP {res.status_code}"):
            passed += 1

        # 11. Analytics regression check
        total += 1
        print(f"\n[{total}] Analytics endpoint regression check")

        res = client.get("/api/analytics/summary")
        body = res.get_json() or {}
        ok = res.status_code == 200 and body.get("success") is True

        if check("Analytics endpoint still works", ok, f"HTTP {res.status_code}"):
            passed += 1

        # 12. Health regression check
        total += 1
        print(f"\n[{total}] Health endpoint regression check")

        res = client.get("/api/health")
        body = res.get_json() or {}
        ok = res.status_code == 200 and body.get("success") is True

        if check("Health endpoint still works", ok, f"HTTP {res.status_code}"):
            passed += 1

    finally:
        print("\nCleaning up the uniquely generated test user...")
        cleanup_user(app, user["email"])
        print("Cleanup command completed.")

    print("\n" + "=" * 65)
    print(f"Result: {passed}/{total} tests passed")
    print("=" * 65)

    return passed == total


if __name__ == "__main__":
    try:
        success = run_tests()
        sys.exit(0 if success else 1)
    except Exception as exc:
        print(f"\nTest run failed: {type(exc).__name__}: {exc}")
        sys.exit(1)
