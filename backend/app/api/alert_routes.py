
"""
Alerts REST Routes
Endpoint: /api/alerts
"""

from datetime import datetime
from flask import Blueprint, request

from ..database.db_utils import execute_query, execute_one, db_cursor
from ..utils.response import api_response, error_response
from ..utils.auth_decorator import token_required, roles_required

alert_bp = Blueprint("alerts", __name__, url_prefix="/api/alerts")


@alert_bp.route("", methods=["GET"])
@token_required
def get_alerts():
    """
    GET /api/alerts
    Query Parameters:
      - is_resolved: boolean (default: false to return unresolved alerts)
      - severity: string (INFO, WARNING, CRITICAL)
      - alert_type: string (LOW_STOCK, SALES_DROP, LOW_MARGIN, ANOMALY)
    Requires a valid authentication token.
    """
    is_resolved_param = request.args.get("is_resolved", default="false", type=str)
    severity = request.args.get("severity", type=str)
    alert_type = request.args.get("alert_type", type=str)

    where_clauses = []
    params = []

    if is_resolved_param.lower() in ["true", "1"]:
        where_clauses.append("is_resolved = TRUE")
    elif is_resolved_param.lower() in ["false", "0"]:
        where_clauses.append("is_resolved = FALSE")

    if severity:
        where_clauses.append("severity = %s")
        params.append(severity.upper())

    if alert_type:
        where_clauses.append("alert_type = %s")
        params.append(alert_type.upper())

    where_sql = ("WHERE " + " AND ".join(where_clauses)) if where_clauses else ""

    sql = f"""
        SELECT id, alert_type, severity, title, message, is_resolved, resolved_at, created_at
        FROM alerts
        {where_sql}
        ORDER BY
            CASE severity
                WHEN 'CRITICAL' THEN 1
                WHEN 'WARNING' THEN 2
                ELSE 3
            END,
            created_at DESC;
    """

    alerts = execute_query(sql, tuple(params))
    return api_response(data=alerts, message="Alerts retrieved successfully")


@alert_bp.route("/<int:alert_id>", methods=["GET"])
@token_required
def get_alert_by_id(alert_id):
    """
    GET /api/alerts/<id>
    Requires a valid authentication token.
    """
    sql = """
        SELECT id, alert_type, severity, title, message,
               is_resolved, resolved_at, created_at
        FROM alerts
        WHERE id = %s;
    """

    alert = execute_one(sql, (alert_id,))

    if not alert:
        return error_response(message="Alert not found", status_code=404)

    return api_response(data=alert, message="Alert retrieved successfully")


@alert_bp.route("/<int:alert_id>/resolve", methods=["PATCH"])
@token_required
@roles_required("admin", "sales_manager")
def resolve_alert(alert_id):
    """
    PATCH /api/alerts/<id>/resolve
    Marks an alert as resolved.
    Requires a valid token and admin or sales_manager role.
    """
    check_sql = "SELECT id, is_resolved FROM alerts WHERE id = %s;"
    alert = execute_one(check_sql, (alert_id,))

    if not alert:
        return error_response(message="Alert not found", status_code=404)

    if alert["is_resolved"]:
        return api_response(data=alert, message="Alert is already resolved")

    now = datetime.now()

    with db_cursor() as cursor:
        cursor.execute(
            """
            UPDATE alerts
            SET is_resolved = TRUE, resolved_at = %s
            WHERE id = %s;
            """,
            (now, alert_id),
        )

    updated_alert = execute_one(
        """
        SELECT id, alert_type, severity, title,
               is_resolved, resolved_at
        FROM alerts
        WHERE id = %s;
        """,
        (alert_id,),
    )

    return api_response(
        data=updated_alert,
        message="Alert marked as resolved",
    )
