"""
Customers REST Routes
Endpoint: /api/customers
"""

from flask import Blueprint, request
from ..database.db_utils import execute_query, execute_one, execute_count
from ..utils.response import api_response, error_response

customer_bp = Blueprint("customers", __name__, url_prefix="/api/customers")


@customer_bp.route("", methods=["GET"])
def get_customers():
    """
    GET /api/customers
    Query Parameters:
      - page: int (default 1)
      - per_page: int (default 10)
      - city: string (optional)
      - search: string (optional, searches name or email)
    """
    page = max(1, request.args.get("page", default=1, type=int))
    per_page = min(100, max(1, request.args.get("per_page", default=10, type=int)))
    offset = (page - 1) * per_page

    city = request.args.get("city", type=str)
    search = request.args.get("search", type=str)

    where_clauses = ["1=1"]
    params = []

    if city:
        where_clauses.append("c.city = %s")
        params.append(city)

    if search:
        where_clauses.append("(c.first_name LIKE %s OR c.last_name LIKE %s OR c.email LIKE %s)")
        params.extend([f"%{search}%", f"%{search}%", f"%{search}%"])

    where_sql = " AND ".join(where_clauses)

    count_sql = f"SELECT COUNT(*) FROM customers c WHERE {where_sql};"
    total = execute_count(count_sql, tuple(params))

    data_sql = f"""
        SELECT
            c.id,
            c.first_name,
            c.last_name,
            c.email,
            c.phone,
            c.city,
            c.state,
            c.postal_code,
            c.signup_date,
            COUNT(o.id) AS total_orders,
            COALESCE(ROUND(SUM(CASE WHEN o.status = 'COMPLETED' THEN o.total_amount ELSE 0 END), 2), 0.00) AS lifetime_spend,
            MAX(o.order_date) AS last_order_date
        FROM customers c
        LEFT JOIN orders o ON c.id = o.customer_id
        WHERE {where_sql}
        GROUP BY c.id, c.first_name, c.last_name, c.email, c.phone, c.city, c.state, c.postal_code, c.signup_date
        ORDER BY lifetime_spend DESC
        LIMIT %s OFFSET %s;
    """
    query_params = list(params) + [per_page, offset]
    customers = execute_query(data_sql, tuple(query_params))

    meta = {
        "page": page,
        "per_page": per_page,
        "total": total,
        "total_pages": (total + per_page - 1) // per_page if per_page > 0 else 1,
    }

    return api_response(data=customers, message="Customers retrieved successfully", meta=meta)


@customer_bp.route("/<int:customer_id>", methods=["GET"])
def get_customer_by_id(customer_id):
    """
    GET /api/customers/<id>
    Returns customer profile and recent orders.
    """
    cust_sql = """
        SELECT id, first_name, last_name, email, phone, city, state, postal_code, signup_date, created_at
        FROM customers
        WHERE id = %s;
    """
    customer = execute_one(cust_sql, (customer_id,))
    if not customer:
        return error_response(message="Customer not found", status_code=404)

    orders_sql = """
        SELECT id, order_date, status, total_amount, payment_method, shipping_city
        FROM orders
        WHERE customer_id = %s
        ORDER BY order_date DESC
        LIMIT 20;
    """
    orders = execute_query(orders_sql, (customer_id,))
    customer["recent_orders"] = orders

    return api_response(data=customer, message="Customer details retrieved successfully")


@customer_bp.route("/top", methods=["GET"])
def get_top_customers():
    """
    GET /api/customers/top?limit=5
    Returns top customers ranked by lifetime completed spend.
    """
    limit = min(50, max(1, request.args.get("limit", default=5, type=int)))
    sql = """
        SELECT
            c.id,
            CONCAT(c.first_name, ' ', c.last_name) AS customer_name,
            c.email,
            c.city,
            COUNT(o.id) AS total_orders,
            ROUND(SUM(o.total_amount), 2) AS lifetime_spend
        FROM customers c
        JOIN orders o ON c.id = o.customer_id
        WHERE o.status = 'COMPLETED'
        GROUP BY c.id, customer_name, c.email, c.city
        ORDER BY lifetime_spend DESC
        LIMIT %s;
    """
    top_customers = execute_query(sql, (limit,))
    return api_response(data=top_customers, message="Top customers retrieved successfully")
