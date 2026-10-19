"""
Discount Effectiveness & Margin Compression Service
Analyzes how discounts impact order volume, sales revenue, and profit margins.
Identifies products suffering from aggressive promotional erosion.
"""

import pandas as pd
from ..database.db_utils import execute_query


def compute_discount_effectiveness():
    """
    Evaluates discount tier elasticity and margin compression across order items.

    :return: dict with tier summaries, margin compression items, and macro discount impact metrics.
    """
    sql = """
        SELECT
            oi.id AS item_id,
            oi.order_id,
            oi.product_id,
            p.sku,
            p.name AS product_name,
            c.name AS category_name,
            oi.quantity,
            oi.unit_price,
            oi.unit_cost,
            oi.discount_amount,
            oi.line_total,
            oi.line_profit,
            (oi.quantity * oi.unit_price) AS gross_line_total
        FROM order_items oi
        JOIN products p ON oi.product_id = p.id
        JOIN categories c ON p.category_id = c.id
        JOIN orders o ON oi.order_id = o.id
        WHERE o.status = 'COMPLETED';
    """
    rows = execute_query(sql)

    if not rows:
        return {
            "summary": {},
            "discount_tiers": [],
            "margin_compressed_products": [],
        }

    df = pd.DataFrame(rows)
    df["quantity"] = df["quantity"].astype(int)
    df["discount_amount"] = df["discount_amount"].astype(float)
    df["line_total"] = df["line_total"].astype(float)
    df["line_profit"] = df["line_profit"].astype(float)
    df["gross_line_total"] = df["gross_line_total"].astype(float)

    # Calculate Discount Rate per Item (%)
    df["discount_rate_pct"] = df.apply(
        lambda r: round((r["discount_amount"] / r["gross_line_total"] * 100), 1) if r["gross_line_total"] > 0 else 0.0,
        axis=1
    )

    # Realized Margin (%)
    df["realized_margin_pct"] = df.apply(
        lambda r: round((r["line_profit"] / r["line_total"] * 100), 1) if r["line_total"] > 0 else 0.0,
        axis=1
    )

    # 1. Categorize into Discount Tiers
    def assign_discount_tier(rate):
        if rate == 0:
            return "1. No Discount (0%)"
        elif rate <= 10.0:
            return "2. Low Discount (1-10%)"
        elif rate <= 20.0:
            return "3. Moderate Discount (11-20%)"
        else:
            return "4. Deep Discount (>20%)"

    df["discount_tier"] = df["discount_rate_pct"].apply(assign_discount_tier)

    # 2. Tier Grouping Analysis
    tier_group = df.groupby("discount_tier").agg(
        items_count=("item_id", "count"),
        units_sold=("quantity", "sum"),
        gross_sales=("gross_line_total", "sum"),
        discounts_given=("discount_amount", "sum"),
        net_revenue=("line_total", "sum"),
        total_profit=("line_profit", "sum"),
    ).reset_index()

    tier_group["gross_sales"] = tier_group["gross_sales"].round(2)
    tier_group["discounts_given"] = tier_group["discounts_given"].round(2)
    tier_group["net_revenue"] = tier_group["net_revenue"].round(2)
    tier_group["total_profit"] = tier_group["total_profit"].round(2)

    tier_group["realized_margin_pct"] = (
        (tier_group["total_profit"] / tier_group["net_revenue"]) * 100
    ).fillna(0).round(1)

    tier_group["effective_discount_rate_pct"] = (
        (tier_group["discounts_given"] / tier_group["gross_sales"]) * 100
    ).fillna(0).round(1)

    tier_summaries = tier_group.to_dict(orient="records")

    # 3. Margin Compression by Product (Products where discounts eroded profit margins significantly)
    prod_disc = df.groupby(["product_id", "sku", "product_name", "category_name"]).agg(
        units_sold=("quantity", "sum"),
        gross_sales=("gross_line_total", "sum"),
        total_discounts=("discount_amount", "sum"),
        net_revenue=("line_total", "sum"),
        total_profit=("line_profit", "sum"),
    ).reset_index()

    prod_disc["unconstrained_profit"] = prod_disc["total_profit"] + prod_disc["total_discounts"]
    prod_disc["undiscounted_margin_pct"] = (
        (prod_disc["unconstrained_profit"] / prod_disc["gross_sales"]) * 100
    ).round(1)
    prod_disc["realized_margin_pct"] = (
        (prod_disc["total_profit"] / prod_disc["net_revenue"]) * 100
    ).round(1)
    prod_disc["margin_drop_pct"] = (
        prod_disc["undiscounted_margin_pct"] - prod_disc["realized_margin_pct"]
    ).clip(lower=0.0).round(1)

    # Filter products that received discounts and suffered margin compression
    compressed_products = (
        prod_disc[prod_disc["total_discounts"] > 0]
        .sort_values(by="total_discounts", ascending=False)
        .head(10)
        .to_dict(orient="records")
    )

    # 4. Overall Macro Summary
    total_gross = df["gross_line_total"].sum()
    total_discounts = df["discount_amount"].sum()
    total_net = df["line_total"].sum()
    total_profit = df["line_profit"].sum()

    overall_disc_pct = round((total_discounts / total_gross * 100), 1) if total_gross > 0 else 0.0
    overall_margin_pct = round((total_profit / total_net * 100), 1) if total_net > 0 else 0.0
    potential_margin_pct = round(((total_profit + total_discounts) / total_gross * 100), 1) if total_gross > 0 else 0.0

    return {
        "summary": {
            "total_gross_sales": round(float(total_gross), 2),
            "total_discounts_given": round(float(total_discounts), 2),
            "total_net_revenue": round(float(total_net), 2),
            "total_profit": round(float(total_profit), 2),
            "overall_discount_rate_pct": overall_disc_pct,
            "realized_profit_margin_pct": overall_margin_pct,
            "undiscounted_potential_margin_pct": potential_margin_pct,
            "margin_eroded_by_discounts_pct": round(potential_margin_pct - overall_margin_pct, 1),
        },
        "discount_tiers": tier_summaries,
        "margin_compressed_products": compressed_products,
    }
