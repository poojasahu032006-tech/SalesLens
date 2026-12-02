
"""
Analytics REST Routes
Endpoint: /api/analytics
Exposes business intelligence KPIs and Python Pandas analytics engine endpoints.
"""

from flask import Blueprint, request
from ..database.db_utils import db_cursor, execute_query
from ..utils.response import api_response, error_response
from ..services import (
    compute_rfm_segmentation,
    compute_sales_trends,
    compute_product_profitability,
    compute_customer_analytics,
    compute_discount_effectiveness,
    generate_business_insights,
)

analytics_bp = Blueprint("analytics", __name__, url_prefix="/api/analytics")


@analytics_bp.route("/summary", methods=["GET"])
def get_analytics_summary():
    """
    GET /api/analytics/summary
    Returns top-level business health KPIs.
    Uses one database connection for all summary queries.
    """

    orders_sql = """
        SELECT
            COUNT(id) AS total_orders,
            SUM(CASE WHEN status = 'COMPLETED' THEN 1 ELSE 0 END) AS completed_orders,
            ROUND(SUM(CASE WHEN status = 'COMPLETED' THEN total_amount ELSE 0 END), 2) AS total_sales,
            ROUND(SUM(CASE WHEN status = 'COMPLETED' THEN subtotal ELSE 0 END), 2) AS gross_subtotal,
            ROUND(SUM(CASE WHEN status = 'COMPLETED' THEN discount_amount ELSE 0 END), 2) AS total_discounts,
            ROUND(AVG(CASE WHEN status = 'COMPLETED' THEN total_amount ELSE NULL END), 2) AS average_order_value
        FROM orders;
    """

    profit_sql = """
        SELECT
            ROUND(SUM(oi.line_profit), 2) AS total_profit
        FROM order_items oi
        JOIN orders o ON oi.order_id = o.id
        WHERE o.status = 'COMPLETED';
    """

    cust_sql = """
        SELECT COUNT(*) AS total_customers
        FROM customers;
    """

    inv_sql = """
        SELECT COUNT(*) AS low_stock_count
        FROM inventory
        WHERE stock_quantity <= reorder_level;
    """

    alert_sql = """
        SELECT COUNT(*) AS active_alerts
        FROM alerts
        WHERE is_resolved = FALSE;
    """

    # Execute all five queries using one database connection.
    with db_cursor() as cursor:
        cursor.execute(orders_sql)
        sales_kpis = cursor.fetchone()

        cursor.execute(profit_sql)
        profit_data = cursor.fetchone()

        cursor.execute(cust_sql)
        cust_data = cursor.fetchone()

        cursor.execute(inv_sql)
        inv_data = cursor.fetchone()

        cursor.execute(alert_sql)
        alert_data = cursor.fetchone()

    total_profit = float(profit_data["total_profit"] or 0)
    total_sales = float(sales_kpis["total_sales"] or 0)

    profit_margin_pct = (
        round((total_profit / total_sales * 100), 1)
        if total_sales > 0 else 0.0
    )

    summary = {
        "kpis": {
            "total_sales": total_sales,
            "total_profit": total_profit,
            "profit_margin_pct": profit_margin_pct,
            "average_order_value": float(
                sales_kpis["average_order_value"] or 0
            ),
            "completed_orders": int(
                sales_kpis["completed_orders"] or 0
            ),
            "total_orders": int(sales_kpis["total_orders"] or 0),
            "total_customers": int(cust_data["total_customers"] or 0),
            "total_discounts": float(
                sales_kpis["total_discounts"] or 0
            ),
        },
        "inventory": {
            "low_stock_products": int(inv_data["low_stock_count"] or 0),
        },
        "alerts": {
            "unresolved_count": int(alert_data["active_alerts"] or 0),
        },
    }

    return api_response(
        data=summary,
        message="Analytics executive summary retrieved successfully"
    )


@analytics_bp.route("/sales-by-city", methods=["GET"])
def get_sales_by_city():
    sql = """
        SELECT
            shipping_city AS city,
            COUNT(id) AS total_orders,
            ROUND(SUM(total_amount), 2) AS total_revenue,
            ROUND(AVG(total_amount), 2) AS average_order_value
        FROM orders
        WHERE status = 'COMPLETED'
        GROUP BY shipping_city
        ORDER BY total_revenue DESC;
    """
    city_sales = execute_query(sql)
    return api_response(
        data=city_sales,
        message="City-wise sales metrics retrieved successfully"
    )


@analytics_bp.route("/sales-by-category", methods=["GET"])
def get_sales_by_category():
    sql = """
        SELECT
            c.id AS category_id,
            c.name AS category_name,
            SUM(oi.quantity) AS units_sold,
            ROUND(SUM(oi.line_total), 2) AS total_revenue,
            ROUND(SUM(oi.line_profit), 2) AS total_profit,
            ROUND((SUM(oi.line_profit) / SUM(oi.line_total)) * 100, 1) AS margin_pct
        FROM order_items oi
        JOIN products p ON oi.product_id = p.id
        JOIN categories c ON p.category_id = c.id
        JOIN orders o ON oi.order_id = o.id
        WHERE o.status = 'COMPLETED'
        GROUP BY c.id, c.name
        ORDER BY total_revenue DESC;
    """
    category_sales = execute_query(sql)
    return api_response(
        data=category_sales,
        message="Category-wise sales metrics retrieved successfully"
    )


@analytics_bp.route("/rfm", methods=["GET"])
def get_rfm_analytics():
    try:
        data = compute_rfm_segmentation()
        return api_response(
            data=data,
            message="RFM customer segmentation computed successfully"
        )
    except Exception as e:
        return error_response(
            message="Failed to compute RFM segmentation",
            status_code=500,
            details=str(e)
        )


@analytics_bp.route("/sales-trends", methods=["GET"])
def get_sales_trends():
    try:
        days = request.args.get("days", default=180, type=int)
        data = compute_sales_trends(days=days)
        return api_response(
            data=data,
            message="Sales trends and velocity computed successfully"
        )
    except Exception as e:
        return error_response(
            message="Failed to compute sales trends",
            status_code=500,
            details=str(e)
        )


@analytics_bp.route("/product-profitability", methods=["GET"])
def get_product_profitability():
    try:
        data = compute_product_profitability()
        return api_response(
            data=data,
            message="Product profitability analysis computed successfully"
        )
    except Exception as e:
        return error_response(
            message="Failed to compute product profitability",
            status_code=500,
            details=str(e)
        )


@analytics_bp.route("/customer-summary", methods=["GET"])
def get_customer_summary():
    try:
        data = compute_customer_analytics()
        return api_response(
            data=data,
            message="Customer analytics summary computed successfully"
        )
    except Exception as e:
        return error_response(
            message="Failed to compute customer analytics",
            status_code=500,
            details=str(e)
        )


@analytics_bp.route("/discount-effectiveness", methods=["GET"])
def get_discount_effectiveness():
    try:
        data = compute_discount_effectiveness()
        return api_response(
            data=data,
            message="Discount effectiveness analysis computed successfully"
        )
    except Exception as e:
        return error_response(
            message="Failed to compute discount analysis",
            status_code=500,
            details=str(e)
        )


@analytics_bp.route("/business-insights", methods=["GET"])
def get_business_insights():
    try:
        data = generate_business_insights()
        return api_response(
            data=data,
            message="Business insights and dynamic alerts generated successfully"
        )
    except Exception as e:
        return error_response(
            message="Failed to generate business insights",
            status_code=500,
            details=str(e)
        )
