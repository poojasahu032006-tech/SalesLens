"""
Health Check REST Route
Endpoint: /api/health
Verifies application status and live MySQL database connectivity.
"""

from datetime import datetime
from flask import Blueprint
from ..database.db_utils import check_db_health
from ..utils.response import api_response, error_response

health_bp = Blueprint("health", __name__, url_prefix="/api/health")


@health_bp.route("", methods=["GET"])
def health_check():
    """
    GET /api/health
    Returns service health and MySQL connection status.
    """
    is_healthy, msg, version, db_name = check_db_health()

    health_info = {
        "status": "healthy" if is_healthy else "degraded",
        "timestamp": datetime.utcnow().isoformat() + "Z",
        "service": "SalesLens REST API",
        "version": "1.0.0",
        "database": {
            "connected": is_healthy,
            "name": db_name,
            "server_version": version,
            "message": msg,
        },
    }

    if is_healthy:
        return api_response(data=health_info, message="SalesLens API is healthy and operational")
    else:
        return error_response(message="Database connectivity issue", status_code=503, details=health_info)
