"""
Inventory REST Routes
Endpoint: /api/inventory
"""

from flask import Blueprint, request
from ..database.db_utils import execute_query, execute_one, execute_count
from ..utils.response import api_response, error_response

inventory_bp = Blueprint("inventory", __name__, url_prefix="/api/inventory")


@inventory_bp.route("", methods=["GET"])
def get_inventory():
    """
    GET /api/inventory
    Query Parameters:
      - page: int (default 1)
      - per_page: int (default 10)
      - low_stock_only: boolean (optional)
      - category_id: int (optional)
    """
    page = max(1, request.args.get("page", default=1, type=int))
    per_page = min(100, max(1, request.args.get("per_page", default=10, type=int)))
    offset = (page - 1) * per_page

    low_stock_only = request.args.get("low_stock_only", type=str)
    category_id = request.args.get("category_id", type=int)

    where_clauses = ["1=1"]
    params = []

    if low_stock_only and low_stock_only.lower() in ["true", "1"]:
        where_clauses.append("i.stock_quantity <= i.reorder_level")

    if category_id is not None:
        where_clauses.append("p.category_id = %s")
        params.append(category_id)

    where_sql = " AND ".join(where_clauses)

    count_sql = f"""
        SELECT COUNT(*)
        FROM inventory i
        JOIN products p ON i.product_id = p.id
        WHERE {where_sql};
    """
    total = execute_count(count_sql, tuple(params))

    data_sql = f"""
        SELECT
            i.id,
            i.product_id,
            p.sku,
            p.name AS product_name,
            c.name AS category_name,
            i.stock_quantity,
            i.reorder_level,
            i.last_restocked_at,
            i.updated_at,
            CASE
                WHEN i.stock_quantity = 0 THEN 'OUT_OF_STOCK'
                WHEN i.stock_quantity <= i.reorder_level THEN 'LOW_STOCK'
                ELSE 'HEALTHY'
            END AS stock_status
        FROM inventory i
        JOIN products p ON i.product_id = p.id
        JOIN categories c ON p.category_id = c.id
        WHERE {where_sql}
        ORDER BY i.stock_quantity ASC
        LIMIT %s OFFSET %s;
    """
    query_params = list(params) + [per_page, offset]
    inventory = execute_query(data_sql, tuple(query_params))

    meta = {
        "page": page,
        "per_page": per_page,
        "total": total,
        "total_pages": (total + per_page - 1) // per_page if per_page > 0 else 1,
    }

    return api_response(data=inventory, message="Inventory retrieved successfully", meta=meta)


@inventory_bp.route("/low-stock", methods=["GET"])
def get_low_stock_items():
    """
    GET /api/inventory/low-stock
    Returns all products that have reached or breached their reorder threshold.
    """
    sql = """
        SELECT
            i.id,
            i.product_id,
            p.sku,
            p.name AS product_name,
            c.name AS category_name,
            p.unit_price,
            i.stock_quantity,
            i.reorder_level,
            (i.reorder_level - i.stock_quantity) AS deficit,
            i.last_restocked_at
        FROM inventory i
        JOIN products p ON i.product_id = p.id
        JOIN categories c ON p.category_id = c.id
        WHERE i.stock_quantity <= i.reorder_level
        ORDER BY i.stock_quantity ASC;
    """
    low_stock = execute_query(sql)
    return api_response(data=low_stock, message="Low stock items retrieved successfully")


@inventory_bp.route("/summary", methods=["GET"])
def get_inventory_summary():
    """
    GET /api/inventory/summary
    Returns aggregate inventory stock levels and counts.
    """
    sql = """
        SELECT
            COUNT(i.id) AS total_tracked_products,
            SUM(i.stock_quantity) AS total_units_in_stock,
            SUM(CASE WHEN i.stock_quantity = 0 THEN 1 ELSE 0 END) AS out_of_stock_count,
            SUM(CASE WHEN i.stock_quantity > 0 AND i.stock_quantity <= i.reorder_level THEN 1 ELSE 0 END) AS low_stock_count,
            SUM(CASE WHEN i.stock_quantity > i.reorder_level THEN 1 ELSE 0 END) AS healthy_stock_count
        FROM inventory i;
    """
    summary = execute_one(sql)
    return api_response(data=summary, message="Inventory summary retrieved successfully")
