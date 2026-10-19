
"""
SalesLens Backend Application Configuration
Loads settings securely from environment variables.
"""

import os
from pathlib import Path
from dotenv import load_dotenv

# Base Directory paths
BACKEND_DIR = Path(__file__).resolve().parent.parent
ROOT_DIR = BACKEND_DIR.parent

# Load .env file
dotenv_path = BACKEND_DIR / ".env"
if not dotenv_path.exists():
    dotenv_path = ROOT_DIR / ".env"

load_dotenv(dotenv_path=dotenv_path, override=True)


class Config:
    """Base Configuration."""

    SECRET_KEY = os.getenv("SECRET_KEY", "saleslens-dev-secret-key-change-in-prod")

    # JWT Authentication Configuration
    JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY")
    JWT_ALGORITHM = "HS256"
    JWT_EXPIRATION_HOURS = 2

    # Database
    DB_HOST = os.getenv("DB_HOST", "localhost")
    DB_PORT = int(os.getenv("DB_PORT", 3306))
    DB_USER = os.getenv("DB_USER", "root")
    DB_PASSWORD = os.getenv("DB_PASSWORD") or os.getenv("MYSQL_PWD", "")
    DB_NAME = os.getenv("DB_NAME", "saleslens_db")

    # CORS
    CORS_ORIGIN = os.getenv("CORS_ORIGIN", "http://localhost:5173")

    # JSON Formatting
    JSON_SORT_KEYS = False


class DevelopmentConfig(Config):
    """Development Configuration."""
    DEBUG = True
    TESTING = False


class TestingConfig(Config):
    """Testing Configuration."""
    DEBUG = True
    TESTING = True
    DB_NAME = os.getenv("TEST_DB_NAME", "saleslens_test_db")


class ProductionConfig(Config):
    """Production Configuration."""
    DEBUG = False
    TESTING = False


config_by_name = {
    "development": DevelopmentConfig,
    "testing": TestingConfig,
    "production": ProductionConfig,
    "default": DevelopmentConfig,
}
