"""
Customer Analytics Service
Computes behavioral customer summaries, lifetime spend rankings,
and geographic city-level demographic concentrations using Pandas.
"""

import pandas as pd
from ..database.db_utils import execute_query


def compute_customer_analytics():
    """
    Computes holistic customer behavioral metrics and regional city distribution.

    :return: dict with customer metrics summary, top customer leaderboard, and city distribution.
    """
    sql = """
        SELECT
            c.id AS customer_id,
            CONCAT(c.first_name, ' ', c.last_name) AS customer_name,
            c.email,
            c.city,
            c.state,
            c.signup_date,
            o.id AS order_id,
            o.total_amount,
            o.order_date,
            o.status
        FROM customers c
        LEFT JOIN orders o ON c.id = o.customer_id AND o.status = 'COMPLETED';
    """
    rows = execute_query(sql)

    if not rows:
        return {
            "summary": {},
            "top_customers": [],
            "city_distribution": [],
        }

    df = pd.DataFrame(rows)

    # 1. Customer-level aggregation
    def aggregate_customer(group):
        completed = group.dropna(subset=["order_id"])
        orders_count = len(completed)
        total_spend = completed["total_amount"].astype(float).sum() if orders_count > 0 else 0.0
        aov = (total_spend / orders_count) if orders_count > 0 else 0.0

        return pd.Series({
            "customer_name": group["customer_name"].iloc[0],
            "email": group["email"].iloc[0],
            "city": group["city"].iloc[0],
            "state": group["state"].iloc[0],
            "signup_date": group["signup_date"].iloc[0],
            "total_orders": orders_count,
            "total_spend": round(total_spend, 2),
            "average_order_value": round(aov, 2),
            "last_order_date": completed["order_date"].max() if orders_count > 0 else None,
        })

    cust_df = df.groupby("customer_id", group_keys=False).apply(aggregate_customer).reset_index()

    # Total KPIs
    total_customers = len(cust_df)
    active_customers = len(cust_df[cust_df["total_orders"] > 0])
    total_spend_all = round(float(cust_df["total_spend"].sum()), 2)
    overall_aov = round((total_spend_all / cust_df["total_orders"].sum()), 2) if cust_df["total_orders"].sum() > 0 else 0.0
    avg_customer_ltv = round((total_spend_all / total_customers), 2) if total_customers > 0 else 0.0

    # 2. City Distribution Breakdown
    city_df = cust_df.groupby("city").agg(
        customer_count=("customer_id", "count"),
        total_revenue=("total_spend", "sum"),
        total_orders=("total_orders", "sum"),
    ).reset_index()

    city_df["total_revenue"] = city_df["total_revenue"].round(2)
    city_df["avg_spend_per_customer"] = (city_df["total_revenue"] / city_df["customer_count"]).round(2)
    city_df["revenue_share_pct"] = ((city_df["total_revenue"] / total_spend_all) * 100).round(1) if total_spend_all > 0 else 0.0
    city_df["customer_share_pct"] = ((city_df["customer_count"] / total_customers) * 100).round(1) if total_customers > 0 else 0.0

    city_distribution = (
        city_df.sort_values(by="total_revenue", ascending=False)
        .to_dict(orient="records")
    )

    # 3. Top Customers Leaderboard
    top_customers = (
        cust_df.sort_values(by="total_spend", ascending=False)
        .head(15)
        .to_dict(orient="records")
    )

    return {
        "summary": {
            "total_registered_customers": total_customers,
            "active_paying_customers": active_customers,
            "total_customer_spend": total_spend_all,
            "average_customer_ltv": avg_customer_ltv,
            "average_order_value": overall_aov,
        },
        "top_customers": top_customers,
        "city_distribution": city_distribution,
    }
