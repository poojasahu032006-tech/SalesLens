
"""
SalesLens Database Utilities
Provides parameterized execution helpers and isolates database logic
from REST controllers.
"""

from contextlib import contextmanager
from flask import current_app, has_app_context
from .connection import get_db_connection


@contextmanager
def db_cursor():
    """
    Yield a MySQL dictionary cursor.
    Uses the active Flask app's database configuration when available.
    """
    if has_app_context():
        db_name = current_app.config.get("DB_NAME", "saleslens_db")
    else:
        db_name = None

    conn = get_db_connection(
        include_database=True,
        database_name=db_name,
    )

    try:
        with conn.cursor() as cursor:
            yield cursor
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def execute_query(sql, params=None, cursor=None):
    """
    Execute a parameterized query and return all matching rows.

    If an existing cursor is supplied, reuse its database connection.
    Otherwise, create and close a connection automatically.
    """
    if cursor is not None:
        cursor.execute(sql, params or ())
        return cursor.fetchall()

    with db_cursor() as active_cursor:
        active_cursor.execute(sql, params or ())
        return active_cursor.fetchall()


def execute_one(sql, params=None):
    """Execute a parameterized query and return one matching row."""
    with db_cursor() as cursor:
        cursor.execute(sql, params or ())
        return cursor.fetchone()


def execute_count(sql, params=None):
    """Execute a COUNT query and return the integer count."""
    with db_cursor() as cursor:
        cursor.execute(sql, params or ())
        row = cursor.fetchone()
        if not row:
            return 0
        return list(row.values())[0]


def check_db_health():
    """Return connection health, message, MySQL version and database name."""
    try:
        with db_cursor() as cursor:
            cursor.execute(
                "SELECT VERSION() AS version, DATABASE() AS current_db"
            )
            row = cursor.fetchone()
            return (
                True,
                "Connected to MySQL successfully",
                row["version"],
                row["current_db"],
            )
    except Exception as exc:
        return False, str(exc), None, None
