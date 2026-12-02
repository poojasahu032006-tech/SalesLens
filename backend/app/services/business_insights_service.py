
"""
Dynamic Business Insights & Automated Alerts Evaluation Service
Scans live database data to generate real-time alerts and actionable executive recommendations:
1. Low Stock & Out-of-Stock alerts
2. Sales Velocity drops
3. Margin Compression & Low-Margin product detection
4. High-Value customer retention alerts
"""

from ..database.db_utils import db_cursor, execute_query
from .sales_trend_service import compute_sales_trends
from .rfm_service import compute_rfm_segmentation


def generate_business_insights():
    """
    Generates business insights using one shared database connection.
    """
    with db_cursor() as cursor:
        return _generate_business_insights(cursor)


def _generate_business_insights(cursor):
    """
    Evaluates real-time business conditions and returns dynamic alerts
    and strategic recommendations using the supplied database cursor.
    """

    dynamic_alerts = []
    recommendations = []

    # -------------------------------------------------------------------------
    # 1. Inventory Stockout & Low Stock Detection
    # -------------------------------------------------------------------------
    inv_sql = """
        SELECT
            p.id,
            p.sku,
            p.name,
            c.name AS category_name,
            i.stock_quantity,
            i.reorder_level
        FROM inventory i
        JOIN products p ON i.product_id = p.id
        JOIN categories c ON p.category_id = c.id
        WHERE i.stock_quantity <= i.reorder_level
        ORDER BY i.stock_quantity ASC;
    """

    low_stock_items = execute_query(inv_sql, cursor=cursor)

    for item in low_stock_items:
        severity = "CRITICAL" if item["stock_quantity"] < 5 else "WARNING"

        dynamic_alerts.append({
            "type": "LOW_STOCK",
            "severity": severity,
            "title": f"Inventory Deficit: {item['name']} ({item['sku']})",
            "message": f"Stock is currently {item['stock_quantity']} units (threshold: {item['reorder_level']}). Immediate purchase order recommended.",
            "entity": "inventory",
            "entity_id": item["id"],
        })

    if low_stock_items:
        critical_count = sum(
            1 for item in low_stock_items
            if item["stock_quantity"] < 5
        )

        recommendations.append({
            "category": "INVENTORY",
            "priority": "HIGH" if critical_count > 0 else "MEDIUM",
            "headline": f"Restock {len(low_stock_items)} Low-Inventory Products",
            "detail": f"{critical_count} items are critically low (<5 units). Restock {low_stock_items[0]['sku']} first to prevent fulfillment delays.",
        })

    # -------------------------------------------------------------------------
    # 2. Sales Trend & Velocity Alerts
    # -------------------------------------------------------------------------
    trend_data = compute_sales_trends(days=60, cursor=cursor)

    velocity = trend_data.get("velocity", {})
    wow_growth = velocity.get("wow_growth_pct", 0.0)

    if wow_growth <= -15.0:
        dynamic_alerts.append({
            "type": "SALES_DROP",
            "severity": "WARNING",
            "title": f"Sales Deceleration: {abs(wow_growth)}% Weekly Drop",
            "message": f"Revenue for the trailing 7 days (${velocity.get('trailing_7d_revenue', 0):,.2f}) decreased by {abs(wow_growth)}% compared to the prior period (${velocity.get('prior_7d_revenue', 0):,.2f}).",
            "entity": "sales",
            "entity_id": None,
        })

        recommendations.append({
            "category": "MARKETING",
            "priority": "HIGH",
            "headline": "Reactivate Regional Demand",
            "detail": "Week-over-week sales have decelerated. Consider promotional bundling or targeted email pushes in top metropolitan markets.",
        })

    elif wow_growth >= 15.0:
        dynamic_alerts.append({
            "type": "SALES_SURGE",
            "severity": "INFO",
            "title": f"Strong Sales Momentum: +{wow_growth}% Weekly Surge",
            "message": f"Trailing 7-day revenue surged +{wow_growth}% to ${velocity.get('trailing_7d_revenue', 0):,.2f}.",
            "entity": "sales",
            "entity_id": None,
        })

    # -------------------------------------------------------------------------
    # 3. Customer Churn & High-Value Retention Alerts
    # -------------------------------------------------------------------------
    rfm_data = compute_rfm_segmentation(cursor=cursor)

    customers_list = rfm_data.get("customers", [])

    at_risk_count = 0
    high_value_at_risk = []

    for c in customers_list:
        if c.get("segment") == "At Risk Customer":
            at_risk_count += 1

            if c.get("monetary", 0) >= 500:
                high_value_at_risk.append(c)

    if high_value_at_risk:
        top_dormant = high_value_at_risk[0]

        dynamic_alerts.append({
            "type": "CUSTOMER_CHURN_RISK",
            "severity": "WARNING",
            "title": f"High-Value Customer Churn Risk ({len(high_value_at_risk)} accounts)",
            "message": f"{len(high_value_at_risk)} high-value customers with lifetime spend > $500 have not purchased in over 90 days (e.g., {top_dormant['customer_name']} - ${top_dormant['monetary']}).",
            "entity": "customers",
            "entity_id": top_dormant.get("customer_id"),
        })

        recommendations.append({
            "category": "RETENTION",
            "priority": "MEDIUM",
            "headline": f"Win-Back Campaign for {len(high_value_at_risk)} At-Risk Spenders",
            "detail": "Launch a personalized incentive campaign offering an exclusive 10% loyalty discount to customers who haven't ordered recently.",
        })

    # -------------------------------------------------------------------------
    # 4. Low Margin / Discount Erosion Alerts
    # -------------------------------------------------------------------------
    margin_sql = """
        SELECT
            p.id,
            p.sku,
            p.name,
            ROUND((SUM(oi.line_profit) / SUM(oi.line_total)) * 100, 1) AS margin_pct,
            ROUND(SUM(oi.discount_amount), 2) AS total_discounts
        FROM order_items oi
        JOIN products p ON oi.product_id = p.id
        JOIN orders o ON oi.order_id = o.id
        WHERE o.status = 'COMPLETED'
        GROUP BY p.id, p.sku, p.name
        HAVING margin_pct < 20.0 AND total_discounts > 0
        ORDER BY margin_pct ASC
        LIMIT 3;
    """

    low_margin_items = execute_query(margin_sql, cursor=cursor)

    for item in low_margin_items:
        dynamic_alerts.append({
            "type": "LOW_MARGIN",
            "severity": "INFO",
            "title": f"Margin Compression: {item['name']} ({item['sku']})",
            "message": f"Realized margin is down to {item['margin_pct']}% after ${item['total_discounts']} in cumulative discounts.",
            "entity": "products",
            "entity_id": item["id"],
        })

    if low_margin_items:
        recommendations.append({
            "category": "PRICING",
            "priority": "MEDIUM",
            "headline": "Re-evaluate Discount Caps on Low-Margin Catalog Items",
            "detail": f"Items like {low_margin_items[0]['sku']} are generating thin returns ({low_margin_items[0]['margin_pct']}% margin). Cap promotional discount to 10% maximum.",
        })

    # -------------------------------------------------------------------------
    # 5. Business Health Score (0 - 100)
    # -------------------------------------------------------------------------
    health_score = 85

    health_score -= min(15, len(low_stock_items) * 3)

    if wow_growth <= -10:
        health_score -= 10
    elif wow_growth >= 10:
        health_score += 5

    health_score = max(10, min(100, health_score))

    return {
        "business_health_score": health_score,
        "health_status": (
            "EXCELLENT" if health_score >= 85
            else (
                "GOOD" if health_score >= 70
                else "ATTENTION_NEEDED"
            )
        ),
        "alerts_count": len(dynamic_alerts),
        "alerts": dynamic_alerts,
        "recommendations": recommendations,
        "metrics_snapshot": {
            "low_stock_count": len(low_stock_items),
            "weekly_sales_growth_pct": wow_growth,
            "at_risk_customers_count": at_risk_count,
            "high_value_dormant_count": len(high_value_at_risk),
        },
    }
