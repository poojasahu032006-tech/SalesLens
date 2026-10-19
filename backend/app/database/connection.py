"""
SalesLens Database Connection Module
Provides robust connection management and configuration loading from environment variables.
"""

import os
import sys
from pathlib import Path
from dotenv import load_dotenv
import pymysql
import pymysql.cursors

# Locate and load .env file from backend or root directory
CURRENT_DIR = Path(__file__).resolve().parent
BACKEND_DIR = CURRENT_DIR.parent.parent
ROOT_DIR = BACKEND_DIR.parent

dotenv_path = BACKEND_DIR / ".env"
if not dotenv_path.exists():
    dotenv_path = ROOT_DIR / ".env"

load_dotenv(dotenv_path=dotenv_path, override=True)


def get_db_config():
    """Extracts database configuration from environment variables."""
    # Check DB_PASSWORD first, then MYSQL_PWD fallback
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
    }


def get_db_connection(include_database=True):
    """
    Establishes a MySQL connection.

    :param include_database: If False, connects to the MySQL server without selecting a DB
                             (useful for CREATE DATABASE operations).
    :return: pymysql.Connection
    """
    config = get_db_config()
    db_name = config.pop("database") if not include_database else config.get("database")

    try:
        connection = pymysql.connect(
            host=config["host"],
            port=config["port"],
            user=config["user"],
            password=config["password"],
            database=db_name if include_database else None,
            charset=config["charset"],
            cursorclass=config["cursorclass"],
            autocommit=config["autocommit"],
        )
        return connection
    except pymysql.err.OperationalError as e:
        error_code, error_msg = e.args
        if error_code == 1045:
            print("\n" + "=" * 70, file=sys.stderr)
            print(" [DB ERROR] Access denied for user. Invalid MySQL credentials.", file=sys.stderr)
            print(f" Please verify your 'DB_PASSWORD' in: {dotenv_path}", file=sys.stderr)
            print("=" * 70 + "\n", file=sys.stderr)
        elif error_code == 2003:
            print("\n" + "=" * 70, file=sys.stderr)
            print(" [DB ERROR] Cannot connect to MySQL server on localhost:3306.", file=sys.stderr)
            print(" Ensure the MySQL service (e.g., MySQL80/MySQL93) is running.", file=sys.stderr)
            print("=" * 70 + "\n", file=sys.stderr)
        raise
