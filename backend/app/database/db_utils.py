"""
SalesLens Database Utilities
Provides parameterized execution helpers and isolates database logic from REST controllers.
Prevents SQL injection by enforcing parameterized query execution.
"""

from contextlib import contextmanager
from .connection import get_db_connection


@contextmanager
def db_cursor():
    """
    Context manager yielding a MySQL dictionary cursor.
    Ensures connections are properly committed and closed.
    """
    conn = get_db_connection(include_database=True)
    try:
        with conn.cursor() as cursor:
            yield cursor
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def execute_query(sql, params=None):
    """
    Executes a parameterized SQL query and returns all matching rows as dictionaries.

    :param sql: SQL query string with %s parameter placeholders.
    :param params: Tuple or list of parameters.
    :return: List[Dict[str, Any]]
    """
    with db_cursor() as cursor:
        cursor.execute(sql, params or ())
        return cursor.fetchall()


def execute_one(sql, params=None):
    """
    Executes a parameterized SQL query and returns a single matching row as a dictionary.

    :param sql: SQL query string with %s parameter placeholders.
    :param params: Tuple or list of parameters.
    :return: Dict[str, Any] or None
    """
    with db_cursor() as cursor:
        cursor.execute(sql, params or ())
        return cursor.fetchone()


def execute_count(sql, params=None):
    """
    Executes a COUNT query and returns the integer count.
    """
    with db_cursor() as cursor:
        cursor.execute(sql, params or ())
        row = cursor.fetchone()
        if not row:
            return 0
        return list(row.values())[0]


def check_db_health():
    """
    Pings the MySQL database and verifies basic connectivity.
    Returns (status: bool, message: str, version: str)
    """
    try:
        with db_cursor() as cursor:
            cursor.execute("SELECT VERSION() AS version, DATABASE() AS current_db;")
            row = cursor.fetchone()
            return True, "Connected to MySQL successfully", row["version"], row["current_db"]
    except Exception as e:
        return False, str(e), None, None
