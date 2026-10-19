"""
Categories REST Routes
Endpoint: /api/categories
"""

from flask import Blueprint, request
from ..database.db_utils import execute_query, execute_one
from ..utils.response import api_response, error_response

category_bp = Blueprint("categories", __name__, url_prefix="/api/categories")


@category_bp.route("", methods=["GET"])
def get_categories():
    """
    GET /api/categories
    Returns all product categories with associated product count.
    """
    sql = """
        SELECT
            c.id,
            c.name,
            c.description,
            c.created_at,
            COUNT(p.id) AS product_count
        FROM categories c
        LEFT JOIN products p ON c.id = p.category_id AND p.is_active = TRUE
        GROUP BY c.id, c.name, c.description, c.created_at
        ORDER BY c.name ASC;
    """
    categories = execute_query(sql)
    return api_response(data=categories, message="Categories retrieved successfully")


@category_bp.route("/<int:category_id>", methods=["GET"])
def get_category_by_id(category_id):
    """
    GET /api/categories/<id>
    Returns category details and its active products.
    """
    cat_sql = "SELECT id, name, description, created_at FROM categories WHERE id = %s;"
    category = execute_one(cat_sql, (category_id,))

    if not category:
        return error_response(message="Category not found", status_code=404)

    prods_sql = """
        SELECT id, sku, name, cost_price, unit_price, is_active
        FROM products
        WHERE category_id = %s
        ORDER BY name ASC;
    """
    products = execute_query(prods_sql, (category_id,))
    category["products"] = products

    return api_response(data=category, message="Category retrieved successfully")
