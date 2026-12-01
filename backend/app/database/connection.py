
"""
SalesLens Database Connection Module
Loads MySQL configuration from environment variables and supports
database selection through Flask testing/development configuration.
"""

import os
import sys
from pathlib import Path

from dotenv import load_dotenv
import pymysql
import pymysql.cursors

CURRENT_DIR = Path(__file__).resolve().parent
BACKEND_DIR = CURRENT_DIR.parent.parent
ROOT_DIR = BACKEND_DIR.parent

dotenv_path = BACKEND_DIR / ".env"
if not dotenv_path.exists():
    dotenv_path = ROOT_DIR / ".env"

load_dotenv(dotenv_path=dotenv_path, override=True)


def get_db_config():
    """Read MySQL configuration from environment variables."""
    password = os.getenv("DB_PASSWORD")

    if password is None:
        password = os.getenv("MYSQL_PWD", "")

    return {
        "host": os.getenv("DB_HOST", "localhost"),
        "port": int(os.getenv("DB_PORT", 3306)),
        "user": os.getenv("DB_USER", "root"),
        "password": password,
        "database": os.getenv("DB_NAME", "saleslens_db"),
        "charset": "utf8mb4",
        "cursorclass": pymysql.cursors.DictCursor,
        "autocommit": True,
        "ssl_ca": os.getenv("DB_SSL_CA") or None,
    }


def get_db_connection(include_database=True, database_name=None):
    """
    Establish a MySQL connection.

    include_database=False connects without selecting a database.
    database_name overrides the environment database name.
    """
    config = get_db_config()
    default_database = config.pop("database")
    selected_database = (
        database_name if database_name is not None else default_database
    )

    try:
        connection_options = {
            "host": config["host"],
            "port": config["port"],
            "user": config["user"],
            "password": config["password"],
            "database": selected_database if include_database else None,
            "charset": config["charset"],
            "cursorclass": config["cursorclass"],
            "autocommit": config["autocommit"],
        }

        if config["ssl_ca"]:
            connection_options["ssl"] = {
                "ca": config["ssl_ca"],
                "check_hostname": True,
            }

        return pymysql.connect(**connection_options)

    except pymysql.err.OperationalError as exc:
        error_code = exc.args[0] if exc.args else None

        if error_code == 1045:
            print(
                f"\n[DB ERROR] MySQL access denied. "
                f"Check DB_PASSWORD in {dotenv_path}\n",
                file=sys.stderr,
            )
        elif error_code == 2003:
            print(
                "\n[DB ERROR] Cannot connect to MySQL. "
                "Check the database host, port and network connection.\n",
                file=sys.stderr,
            )

        raise
