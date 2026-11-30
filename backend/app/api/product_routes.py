
"""
Products REST Routes
Endpoint: /api/products
"""

from flask import Blueprint, request
from decimal import Decimal, InvalidOperation

from ..database.db_utils import (
    execute_query,
    execute_one,
    execute_count,
    db_cursor,
)
from ..utils.response import api_response, error_response
from ..utils.auth_decorator import token_required, roles_required

product_bp = Blueprint("products", __name__, url_prefix="/api/products")


# =========================================================
# GET ALL PRODUCTS
# =========================================================

@product_bp.route("", methods=["GET"])
def get_products():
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

    count_sql = f"""
        SELECT COUNT(*)
        FROM products p
        WHERE {where_sql}
    """

    total = execute_count(count_sql, tuple(params))

    data_sql = f"""
        SELECT
            p.id,
            p.sku,
            p.name,
            p.description,
            p.cost_price,
            p.unit_price,
            ROUND(p.unit_price - p.cost_price, 2)
                AS profit_margin_amount,
            ROUND(
                ((p.unit_price - p.cost_price) / p.unit_price) * 100,
                1
            ) AS profit_margin_pct,
            p.is_active,
            p.created_at,
            c.id AS category_id,
            c.name AS category_name,
            COALESCE(i.stock_quantity, 0) AS stock_quantity,
            COALESCE(i.reorder_level, 10) AS reorder_level,
            CASE
                WHEN COALESCE(i.stock_quantity, 0) = 0
                    THEN 'OUT_OF_STOCK'
                WHEN COALESCE(i.stock_quantity, 0)
                    <= COALESCE(i.reorder_level, 10)
                    THEN 'LOW_STOCK'
                ELSE 'IN_STOCK'
            END AS stock_status
        FROM products p
        JOIN categories c ON p.category_id = c.id
        LEFT JOIN inventory i ON p.id = i.product_id
        WHERE {where_sql}
        ORDER BY p.name ASC
        LIMIT %s OFFSET %s
    """

    query_params = list(params) + [per_page, offset]
    products = execute_query(data_sql, tuple(query_params))

    meta = {
        "page": page,
        "per_page": per_page,
        "total": total,
        "total_pages": (total + per_page - 1) // per_page if per_page else 1,
    }

    return api_response(
        data=products,
        message="Products retrieved successfully",
        meta=meta,
    )


# =========================================================
# GET PRODUCT BY ID
# =========================================================

@product_bp.route("/<int:product_id>", methods=["GET"])
def get_product_by_id(product_id):

    sql = """
        SELECT
            p.id,
            p.sku,
            p.name,
            p.description,
            p.cost_price,
            p.unit_price,
            ROUND(p.unit_price - p.cost_price, 2) AS unit_margin,
            ROUND(
                ((p.unit_price - p.cost_price) / p.unit_price) * 100,
                1
            ) AS margin_percentage,
            p.is_active,
            p.created_at,
            p.updated_at,
            c.id AS category_id,
            c.name AS category_name,
            i.stock_quantity,
            i.reorder_level,
            i.last_restocked_at,
            CASE
                WHEN i.stock_quantity <= i.reorder_level
                    THEN TRUE
                ELSE FALSE
            END AS is_low_stock
        FROM products p
        JOIN categories c ON p.category_id = c.id
        LEFT JOIN inventory i ON p.id = i.product_id
        WHERE p.id = %s
    """

    product = execute_one(sql, (product_id,))

    if not product:
        return error_response(
            message="Product not found",
            status_code=404,
        )

    return api_response(
        data=product,
        message="Product details retrieved successfully",
    )


# =========================================================
# CREATE PRODUCT (ADMIN ONLY)
# =========================================================

@product_bp.route("", methods=["POST"])
@token_required
@roles_required("admin")
def create_product():

    data = request.get_json(silent=True)

    if not data:
        return error_response(
            message="Request body must contain valid JSON",
            status_code=400,
        )

    name = str(data.get("name", "")).strip()
    sku = str(data.get("sku", "")).strip()
    category_id = data.get("category_id")

    if not name or not sku or category_id is None:
        return error_response(
            message="Product name, SKU and category are required",
            status_code=400,
        )

    try:
        category_id = int(category_id)

        if category_id <= 0:
            raise ValueError

        cost_price = Decimal(str(data.get("cost_price")))
        unit_price = Decimal(str(data.get("unit_price")))
        stock_quantity = int(data.get("stock_quantity", 0))
        reorder_level = int(data.get("reorder_level", 10))

    except (InvalidOperation, ValueError, TypeError):
        return error_response(
            message="Invalid category, price or stock value",
            status_code=400,
        )

    if not cost_price.is_finite() or not unit_price.is_finite():
        return error_response(
            message="Prices must be valid finite numbers",
            status_code=400,
        )

    if cost_price < 0 or unit_price <= 0:
        return error_response(
            message="Cost price cannot be negative and selling price must be greater than zero",
            status_code=400,
        )

    if stock_quantity < 0 or reorder_level < 0:
        return error_response(
            message="Stock values cannot be negative",
            status_code=400,
        )

    description = data.get("description")
    description = (
        str(description).strip() or None
        if description is not None else None
    )

    is_active = data.get("is_active", True)

    if not isinstance(is_active, bool):
        return error_response(
            message="is_active must be true or false",
            status_code=400,
        )

    category = execute_one(
        "SELECT id FROM categories WHERE id = %s",
        (category_id,),
    )

    if not category:
        return error_response(
            message="Selected category does not exist",
            status_code=400,
        )

    existing_product = execute_one(
        "SELECT id FROM products WHERE sku = %s",
        (sku,),
    )

    if existing_product:
        return error_response(
            message="A product with this SKU already exists",
            status_code=409,
        )

    try:
        with db_cursor() as cursor:
            cursor.execute(
                """
                INSERT INTO products (
                    category_id,
                    sku,
                    name,
                    description,
                    cost_price,
                    unit_price,
                    is_active
                )
                VALUES (%s, %s, %s, %s, %s, %s, %s)
                """,
                (
                    category_id,
                    sku,
                    name,
                    description,
                    cost_price,
                    unit_price,
                    is_active,
                ),
            )

            product_id = cursor.lastrowid

            cursor.execute(
                """
                INSERT INTO inventory (
                    product_id,
                    stock_quantity,
                    reorder_level
                )
                VALUES (%s, %s, %s)
                """,
                (product_id, stock_quantity, reorder_level),
            )

    except Exception:
        return error_response(
            message="Unable to create product. Please check the product data and try again.",
            status_code=500,
        )

    created_product = execute_one(
        """
        SELECT
            p.id,
            p.sku,
            p.name,
            p.description,
            p.category_id,
            c.name AS category_name,
            p.cost_price,
            p.unit_price,
            p.is_active,
            i.stock_quantity,
            i.reorder_level,
            p.created_at
        FROM products p
        JOIN categories c ON p.category_id = c.id
        LEFT JOIN inventory i ON p.id = i.product_id
        WHERE p.id = %s
        """,
        (product_id,),
    )

    return api_response(
        data=created_product,
        message="Product created successfully",
        status_code=201,
    )


# =========================================================
# UPDATE PRODUCT (ADMIN ONLY)
# =========================================================

@product_bp.route("/<int:product_id>", methods=["PUT"])
@token_required
@roles_required("admin")
def update_product(product_id):

    data = request.get_json(silent=True)

    if not data:
        return error_response(
            message="Request body must contain valid JSON",
            status_code=400,
        )

    existing_product = execute_one(
        "SELECT id FROM products WHERE id = %s",
        (product_id,),
    )

    if not existing_product:
        return error_response(
            message="Product not found",
            status_code=404,
        )

    name = str(data.get("name", "")).strip()
    sku = str(data.get("sku", "")).strip()
    category_id = data.get("category_id")

    if not name or not sku or category_id is None:
        return error_response(
            message="Product name, SKU and category are required",
            status_code=400,
        )

    try:
        category_id = int(category_id)

        if category_id <= 0:
            raise ValueError

        cost_price = Decimal(str(data.get("cost_price")))
        unit_price = Decimal(str(data.get("unit_price")))
        stock_quantity = int(data.get("stock_quantity", 0))
        reorder_level = int(data.get("reorder_level", 10))

    except (InvalidOperation, ValueError, TypeError):
        return error_response(
            message="Invalid category, price or stock value",
            status_code=400,
        )

    if not cost_price.is_finite() or not unit_price.is_finite():
        return error_response(
            message="Prices must be valid finite numbers",
            status_code=400,
        )

    if cost_price < 0 or unit_price <= 0:
        return error_response(
            message="Invalid product prices",
            status_code=400,
        )

    if stock_quantity < 0 or reorder_level < 0:
        return error_response(
            message="Stock values cannot be negative",
            status_code=400,
        )

    description = data.get("description")
    description = (
        str(description).strip() or None
        if description is not None else None
    )

    is_active = data.get("is_active", True)

    if not isinstance(is_active, bool):
        return error_response(
            message="is_active must be true or false",
            status_code=400,
        )

    category = execute_one(
        "SELECT id FROM categories WHERE id = %s",
        (category_id,),
    )

    if not category:
        return error_response(
            message="Selected category does not exist",
            status_code=400,
        )

    duplicate = execute_one(
        """
        SELECT id FROM products
        WHERE sku = %s AND id != %s
        """,
        (sku, product_id),
    )

    if duplicate:
        return error_response(
            message="Another product already uses this SKU",
            status_code=409,
        )

    try:
        with db_cursor() as cursor:
            cursor.execute(
                """
                UPDATE products
                SET
                    category_id = %s,
                    sku = %s,
                    name = %s,
                    description = %s,
                    cost_price = %s,
                    unit_price = %s,
                    is_active = %s
                WHERE id = %s
                """,
                (
                    category_id,
                    sku,
                    name,
                    description,
                    cost_price,
                    unit_price,
                    is_active,
                    product_id,
                ),
            )

            # Safe inventory UPSERT:
            # Update existing inventory or insert it if missing.
            # Does not depend on cursor.rowcount.
            cursor.execute(
                """
                INSERT INTO inventory (
                    product_id,
                    stock_quantity,
                    reorder_level
                )
                VALUES (%s, %s, %s) AS new
                ON DUPLICATE KEY UPDATE
                    stock_quantity = new.stock_quantity,
                    reorder_level = new.reorder_level
                """,
                (product_id, stock_quantity, reorder_level),
            )

    except Exception:
        return error_response(
            message="Unable to update product. Please try again.",
            status_code=500,
        )

    updated_product = execute_one(
        """
        SELECT
            p.id,
            p.sku,
            p.name,
            p.description,
            p.category_id,
            c.name AS category_name,
            p.cost_price,
            p.unit_price,
            p.is_active,
            i.stock_quantity,
            i.reorder_level
        FROM products p
        JOIN categories c ON p.category_id = c.id
        LEFT JOIN inventory i ON p.id = i.product_id
        WHERE p.id = %s
        """,
        (product_id,),
    )

    return api_response(
        data=updated_product,
        message="Product updated successfully",
    )


# =========================================================
# GET TOP-SELLING PRODUCTS
# =========================================================

@product_bp.route("/top-selling", methods=["GET"])
def get_top_selling_products():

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
        LIMIT %s
    """

    top_products = execute_query(sql, (limit,))

    return api_response(
        data=top_products,
        message="Top selling products retrieved successfully",
    )
