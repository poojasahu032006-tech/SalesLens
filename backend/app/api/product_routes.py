"""
Products REST Routes
Endpoint: /api/products
"""

from flask import Blueprint, request
from ..database.db_utils import execute_query, execute_one, execute_count
from ..utils.response import api_response, error_response

product_bp = Blueprint("products", __name__, url_prefix="/api/products")


@product_bp.route("", methods=["GET"])
def get_products():
    """
    GET /api/products
    Query Parameters:
      - page: int (default 1)
      - per_page: int (default 10, max 100)
      - category_id: int (optional)
      - search: string (optional, searches name or sku)
      - is_active: boolean (optional)
    """
    page = max(1, request.args.get("page", default=1, type=int))
    per_page = min(100, max(1, request.args.get("per_page", default=10, type=int)))
    offset = (page - 1) * per_page

    category_id = request.args.get("category_id", type=int)
    search = request.args.get("search", type=str)
    is_active = request.args.get("is_active", type=str)

    where_clauses = ["1=1"]
    params = []

    if category_id is not None:
        where_clauses.append("p.category_id = %s")
        params.append(category_id)

    if search:
        where_clauses.append("(p.name LIKE %s OR p.sku LIKE %s)")
        params.extend([f"%{search}%", f"%{search}%"])

    if is_active is not None:
        where_clauses.append("p.is_active = %s")
        params.append(1 if is_active.lower() in ["true", "1"] else 0)

    where_sql = " AND ".join(where_clauses)

    count_sql = f"SELECT COUNT(*) FROM products p WHERE {where_sql};"
    total = execute_count(count_sql, tuple(params))

    # Query with category join and inventory join
    data_sql = f"""
        SELECT
            p.id,
            p.sku,
            p.name,
            p.description,
            p.cost_price,
            p.unit_price,
            ROUND(p.unit_price - p.cost_price, 2) AS profit_margin_amount,
            ROUND(((p.unit_price - p.cost_price) / p.unit_price) * 100, 1) AS profit_margin_pct,
            p.is_active,
            p.created_at,
            c.id AS category_id,
            c.name AS category_name,
            COALESCE(i.stock_quantity, 0) AS stock_quantity,
            COALESCE(i.reorder_level, 10) AS reorder_level,
            CASE
                WHEN COALESCE(i.stock_quantity, 0) = 0 THEN 'OUT_OF_STOCK'
                WHEN COALESCE(i.stock_quantity, 0) <= COALESCE(i.reorder_level, 10) THEN 'LOW_STOCK'
                ELSE 'IN_STOCK'
            END AS stock_status
        FROM products p
        JOIN categories c ON p.category_id = c.id
        LEFT JOIN inventory i ON p.id = i.product_id
        WHERE {where_sql}
        ORDER BY p.name ASC
        LIMIT %s OFFSET %s;
    """
    query_params = list(params) + [per_page, offset]
    products = execute_query(data_sql, tuple(query_params))

    meta = {
        "page": page,
        "per_page": per_page,
        "total": total,
        "total_pages": (total + per_page - 1) // per_page if per_page > 0 else 1,
    }

    return api_response(data=products, message="Products retrieved successfully", meta=meta)


@product_bp.route("/<int:product_id>", methods=["GET"])
def get_product_by_id(product_id):
    """
    GET /api/products/<id>
    Returns detailed product info including category and inventory status.
    """
    sql = """
        SELECT
            p.id,
            p.sku,
            p.name,
            p.description,
            p.cost_price,
            p.unit_price,
            ROUND(p.unit_price - p.cost_price, 2) AS unit_margin,
            ROUND(((p.unit_price - p.cost_price) / p.unit_price) * 100, 1) AS margin_percentage,
            p.is_active,
            p.created_at,
            p.updated_at,
            c.id AS category_id,
            c.name AS category_name,
            i.stock_quantity,
            i.reorder_level,
            i.last_restocked_at,
            CASE
                WHEN i.stock_quantity <= i.reorder_level THEN TRUE
                ELSE FALSE
            END AS is_low_stock
        FROM products p
        JOIN categories c ON p.category_id = c.id
        LEFT JOIN inventory i ON p.id = i.product_id
        WHERE p.id = %s;
    """
    product = execute_one(sql, (product_id,))
    if not product:
        return error_response(message="Product not found", status_code=404)

    return api_response(data=product, message="Product details retrieved successfully")


@product_bp.route("/top-selling", methods=["GET"])
def get_top_selling_products():
    """
    GET /api/products/top-selling?limit=5
    Returns top products ranked by units sold and gross revenue.
    """
    limit = min(50, max(1, request.args.get("limit", default=5, type=int)))
    sql = """
        SELECT
            p.id,
            p.sku,
            p.name,
            c.name AS category_name,
            p.unit_price,
            SUM(oi.quantity) AS units_sold,
            ROUND(SUM(oi.line_total), 2) AS total_revenue,
            ROUND(SUM(oi.line_profit), 2) AS total_profit
        FROM order_items oi
        JOIN products p ON oi.product_id = p.id
        JOIN categories c ON p.category_id = c.id
        JOIN orders o ON oi.order_id = o.id
        WHERE o.status = 'COMPLETED'
        GROUP BY p.id, p.sku, p.name, c.name, p.unit_price
        ORDER BY total_revenue DESC
        LIMIT %s;
    """
    top_products = execute_query(sql, (limit,))
    return api_response(data=top_products, message="Top selling products retrieved successfully")
