"""
SalesLens Standard Response Envelope Utility
Provides consistent JSON response formatting across all REST endpoints.
"""

from decimal import Decimal
from datetime import date, datetime
from flask import jsonify


def serialize_data(obj):
    """
    Recursively converts non-JSON-serializable database objects
    (Decimal, datetime, date) into standard JSON primitives.
    """
    if isinstance(obj, list):
        return [serialize_data(item) for item in obj]
    elif isinstance(obj, dict):
        return {k: serialize_data(v) for k, v in obj.items()}
    elif isinstance(obj, Decimal):
        return float(obj)
    elif isinstance(obj, (datetime, date)):
        return obj.isoformat()
    return obj


def api_response(data=None, message="Success", status_code=200, meta=None):
    """
    Builds a standard success response envelope.

    Response format:
    {
        "success": true,
        "message": "Success",
        "data": { ... } or [ ... ],
        "meta": { "total": 100, "page": 1, ... } (optional)
    }
    """
    payload = {
        "success": True,
        "message": message,
        "data": serialize_data(data),
    }
    if meta is not None:
        payload["meta"] = serialize_data(meta)

    return jsonify(payload), status_code


def error_response(message="An error occurred", status_code=400, details=None):
    """
    Builds a standard error response envelope.

    Response format:
    {
        "success": false,
        "error": {
            "message": "...",
            "details": ...
        }
    }
    """
    payload = {
        "success": False,
        "error": {
            "message": message,
        },
    }
    if details is not None:
        payload["error"]["details"] = serialize_data(details)

    return jsonify(payload), status_code
