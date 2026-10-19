"""
Orders REST Routes
Endpoint: /api/orders
"""

from flask import Blueprint, request
from ..database.db_utils import execute_query, execute_one, execute_count
from ..utils.response import api_response, error_response

order_bp = Blueprint("orders", __name__, url_prefix="/api/orders")


@order_bp.route("", methods=["GET"])
def get_orders():
    """
    GET /api/orders
    Query Parameters:
      - page: int (default 1)
      - per_page: int (default 10)
      - status: string (COMPLETED, PENDING, CANCELLED, REFUNDED)
      - customer_id: int (optional)
      - city: string (optional)
    """
    page = max(1, request.args.get("page", default=1, type=int))
    per_page = min(100, max(1, request.args.get("per_page", default=10, type=int)))
    offset = (page - 1) * per_page

    status = request.args.get("status", type=str)
    customer_id = request.args.get("customer_id", type=int)
    city = request.args.get("city", type=str)

    where_clauses = ["1=1"]
    params = []

    if status:
        where_clauses.append("o.status = %s")
        params.append(status.upper())

    if customer_id is not None:
        where_clauses.append("o.customer_id = %s")
        params.append(customer_id)

    if city:
        where_clauses.append("o.shipping_city = %s")
        params.append(city)

    where_sql = " AND ".join(where_clauses)

    count_sql = f"SELECT COUNT(*) FROM orders o WHERE {where_sql};"
    total = execute_count(count_sql, tuple(params))

    data_sql = f"""
        SELECT
            o.id,
            o.customer_id,
            CONCAT(c.first_name, ' ', c.last_name) AS customer_name,
            c.email AS customer_email,
            o.order_date,
            o.status,
            o.subtotal,
            o.discount_amount,
            o.tax_amount,
            o.total_amount,
            o.payment_method,
            o.shipping_city,
            COUNT(oi.id) AS total_items,
            SUM(oi.quantity) AS total_units
        FROM orders o
        JOIN customers c ON o.customer_id = c.id
        LEFT JOIN order_items oi ON o.id = oi.order_id
        WHERE {where_sql}
        GROUP BY o.id, o.customer_id, customer_name, customer_email, o.order_date, o.status,
                 o.subtotal, o.discount_amount, o.tax_amount, o.total_amount, o.payment_method, o.shipping_city
        ORDER BY o.order_date DESC
        LIMIT %s OFFSET %s;
    """
    query_params = list(params) + [per_page, offset]
    orders = execute_query(data_sql, tuple(query_params))

    meta = {
        "page": page,
        "per_page": per_page,
        "total": total,
        "total_pages": (total + per_page - 1) // per_page if per_page > 0 else 1,
    }

    return api_response(data=orders, message="Orders retrieved successfully", meta=meta)


@order_bp.route("/<int:order_id>", methods=["GET"])
def get_order_by_id(order_id):
    """
    GET /api/orders/<id>
    Returns order header details and line items with financial calculations.
    """
    order_sql = """
        SELECT
            o.id,
            o.customer_id,
            CONCAT(c.first_name, ' ', c.last_name) AS customer_name,
            c.email AS customer_email,
            c.phone AS customer_phone,
            o.order_date,
            o.status,
            o.subtotal,
            o.discount_amount,
            o.tax_amount,
            o.total_amount,
            o.payment_method,
            o.shipping_city,
            o.created_at
        FROM orders o
        JOIN customers c ON o.customer_id = c.id
        WHERE o.id = %s;
    """
    order = execute_one(order_sql, (order_id,))
    if not order:
        return error_response(message="Order not found", status_code=404)

    items_sql = """
        SELECT
            oi.id,
            oi.product_id,
            p.sku,
            p.name AS product_name,
            oi.quantity,
            oi.unit_price,
            oi.unit_cost,
            oi.discount_amount,
            oi.line_total,
            oi.line_profit
        FROM order_items oi
        JOIN products p ON oi.product_id = p.id
        WHERE oi.order_id = %s;
    """
    items = execute_query(items_sql, (order_id,))
    order["items"] = items

    return api_response(data=order, message="Order details retrieved successfully")
