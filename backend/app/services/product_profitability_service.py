"""
Product Profitability Analysis Service
Computes product-level and category-level financial metrics using Pandas:
- Gross Revenue
- Total Profit
- Margin Percentage
- High Performers vs Weak Margin Products
"""

import pandas as pd
from ..database.db_utils import execute_query


def compute_product_profitability():
    """
    Computes comprehensive profitability rankings and margins across all products and categories.

    :return: dict with overall portfolio metrics, top performers, weak-margin items, and category rollups.
    """
    sql = """
        SELECT
            p.id AS product_id,
            p.sku,
            p.name AS product_name,
            c.id AS category_id,
            c.name AS category_name,
            p.cost_price,
            p.unit_price,
            COALESCE(SUM(oi.quantity), 0) AS units_sold,
            COALESCE(SUM(oi.discount_amount), 0.0) AS total_discounts,
            COALESCE(SUM(oi.line_total), 0.0) AS total_revenue,
            COALESCE(SUM(oi.line_profit), 0.0) AS total_profit,
            COALESCE(i.stock_quantity, 0) AS current_stock,
            COALESCE(i.reorder_level, 10) AS reorder_level
        FROM products p
        JOIN categories c ON p.category_id = c.id
        LEFT JOIN order_items oi ON p.id = oi.product_id
        LEFT JOIN orders o ON oi.order_id = o.id AND o.status = 'COMPLETED'
        LEFT JOIN inventory i ON p.id = i.product_id
        WHERE p.is_active = TRUE
        GROUP BY p.id, p.sku, p.name, c.id, c.name, p.cost_price, p.unit_price, i.stock_quantity, i.reorder_level;
    """
    rows = execute_query(sql)

    if not rows:
        return {
            "summary": {},
            "top_profitable": [],
            "weak_margins": [],
            "category_profitability": [],
            "all_products": [],
        }

    df = pd.DataFrame(rows)
    df["units_sold"] = df["units_sold"].astype(int)
    df["total_revenue"] = df["total_revenue"].astype(float).round(2)
    df["total_profit"] = df["total_profit"].astype(float).round(2)
    df["total_discounts"] = df["total_discounts"].astype(float).round(2)
    df["cost_price"] = df["cost_price"].astype(float)
    df["unit_price"] = df["unit_price"].astype(float)

    # Calculate Realized Profit Margin Percentage
    # Realized margin = (total_profit / total_revenue) * 100
    df["realized_margin_pct"] = df.apply(
        lambda r: round((r["total_profit"] / r["total_revenue"] * 100), 1) if r["total_revenue"] > 0 else 0.0,
        axis=1
    )

    # Base Catalog Margin (before discounts)
    df["catalog_margin_pct"] = (
        ((df["unit_price"] - df["cost_price"]) / df["unit_price"]) * 100
    ).round(1)

    # Discount Erosion = catalog margin - realized margin
    df["discount_erosion_pct"] = (df["catalog_margin_pct"] - df["realized_margin_pct"]).clip(lower=0.0).round(1)

    # 1. Portfolio Totals
    total_revenue = round(float(df["total_revenue"].sum()), 2)
    total_profit = round(float(df["total_profit"].sum()), 2)
    total_units = int(df["units_sold"].sum())
    overall_margin = round((total_profit / total_revenue * 100), 1) if total_revenue > 0 else 0.0

    # 2. Category Level Rollup
    cat_df = df.groupby(["category_id", "category_name"]).agg(
        product_count=("product_id", "count"),
        units_sold=("units_sold", "sum"),
        revenue=("total_revenue", "sum"),
        profit=("total_profit", "sum"),
    ).reset_index()

    cat_df["revenue"] = cat_df["revenue"].round(2)
    cat_df["profit"] = cat_df["profit"].round(2)
    cat_df["margin_pct"] = (
        (cat_df["profit"] / cat_df["revenue"]) * 100
    ).fillna(0).round(1)
    cat_df["revenue_share_pct"] = (
        (cat_df["revenue"] / total_revenue) * 100
    ).fillna(0).round(1)

    category_summary = cat_df.sort_values(by="revenue", ascending=False).to_dict(orient="records")

    # 3. Top Profitable Products (Ranked by Profit Dollar Contribution)
    top_profitable = (
        df.sort_values(by="total_profit", ascending=False)
        .head(10)
        .to_dict(orient="records")
    )

    # 4. Products with Weak Margins (Ranked by lowest realized margin among products with sales)
    # Threshold: realized margin < 25% or lowest quartile
    weak_margin_items = (
        df[df["units_sold"] > 0]
        .sort_values(by="realized_margin_pct", ascending=True)
        .head(8)
        .to_dict(orient="records")
    )

    all_products = df.sort_values(by="total_revenue", ascending=False).to_dict(orient="records")

    return {
        "summary": {
            "total_revenue": total_revenue,
            "total_profit": total_profit,
            "total_units_sold": total_units,
            "overall_profit_margin_pct": overall_margin,
            "total_products_analyzed": len(df),
        },
        "top_profitable": top_profitable,
        "weak_margins": weak_margin_items,
        "category_profitability": category_summary,
        "all_products": all_products,
    }
