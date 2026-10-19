"""
SalesLens Flask Application Factory
Initializes extensions, loads configuration, configures CORS, and registers blueprints.
"""

import os
from flask import Flask
from flask_cors import CORS
from .config import config_by_name
from .api import register_blueprints
from .utils.response import error_response


def create_app(config_name=None):
    """
    Application Factory Pattern for SalesLens Backend.

    :param config_name: 'development', 'testing', or 'production'
    :return: Flask app instance
    """
    if config_name is None:
        config_name = os.getenv("FLASK_ENV", "development")

    app = Flask(__name__)
    app.config.from_object(config_by_name.get(config_name, config_by_name["default"]))

    # Configure CORS for React frontend (http://localhost:5173)
    cors_origin = app.config.get("CORS_ORIGIN", "http://localhost:5173")
    CORS(
        app,
        resources={r"/api/*": {"origins": [
            cors_origin,
            "http://localhost:5173",
            "http://127.0.0.1:5173",
            "http://localhost:5174",
            "http://127.0.0.1:5174",
        ]}},
        methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
        allow_headers=["Content-Type", "Authorization"],
        supports_credentials=True,
    )

    # Register Blueprints
    register_blueprints(app)

    # Centralized Error Handlers
    @app.errorhandler(400)
    def bad_request(error):
        return error_response(message="Bad Request", status_code=400, details=str(error))

    @app.errorhandler(404)
    def not_found(error):
        return error_response(message="Endpoint or resource not found", status_code=404)

    @app.errorhandler(405)
    def method_not_allowed(error):
        return error_response(message="Method Not Allowed", status_code=405)

    @app.errorhandler(500)
    def internal_server_error(error):
        return error_response(message="Internal Server Error", status_code=500, details=str(error))

    return app
