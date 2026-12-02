
"""
Sales Trend Analysis Service
Computes daily and monthly sales trends, moving averages, sales velocity,
and identifies significant revenue surges or drops using Pandas.
"""

from datetime import datetime, timedelta
import pandas as pd
from ..database.db_utils import execute_query


def compute_sales_trends(days=180, cursor=None):
    """
    Computes time-series sales trends, moving averages, and growth velocity.

    :param days: Number of historical days to inspect for daily trends.
    :param cursor: Optional existing database cursor for connection reuse.
    :return: Dictionary containing monthly trends, daily trends,
             velocity metrics, and significant events.
    """
    sql = """
        SELECT
            o.id AS order_id,
            DATE(o.order_date) AS order_date,
            o.total_amount,
            o.discount_amount,
            o.subtotal,
            SUM(oi.line_profit) AS order_profit
        FROM orders o
        JOIN order_items oi ON o.id = oi.order_id
        WHERE o.status = 'COMPLETED'
        GROUP BY o.id, DATE(o.order_date), o.total_amount, o.discount_amount, o.subtotal
        ORDER BY order_date ASC;
    """

    # Reuse the supplied cursor when available.
    rows = execute_query(sql, cursor=cursor)

    if not rows:
        return {
            "summary": {},
            "monthly_trends": [],
            "daily_trends": [],
            "velocity": {},
            "significant_events": {},
        }

    df = pd.DataFrame(rows)
    df["order_date"] = pd.to_datetime(df["order_date"])
    df["total_amount"] = df["total_amount"].astype(float)
    df["order_profit"] = df["order_profit"].astype(float)

    # 1. Daily Aggregations
    daily_df = df.groupby("order_date").agg(
        revenue=("total_amount", "sum"),
        profit=("order_profit", "sum"),
        order_count=("order_id", "count"),
    ).reset_index()

    # Fill missing dates in range to keep true time-series continuity
    min_date = daily_df["order_date"].min()
    max_date = daily_df["order_date"].max()
    full_idx = pd.date_range(start=min_date, end=max_date, freq="D")
    daily_df = daily_df.set_index("order_date").reindex(
        full_idx, fill_value=0
    ).reset_index()
    daily_df.rename(columns={"index": "order_date"}, inplace=True)

    # 7-day Moving Averages
    daily_df["rolling_7d_revenue"] = (
        daily_df["revenue"].rolling(window=7, min_periods=1).mean().round(2)
    )
    daily_df["rolling_7d_profit"] = (
        daily_df["profit"].rolling(window=7, min_periods=1).mean().round(2)
    )

    # 2. Monthly Trends & MoM Growth
    df["year_month"] = df["order_date"].dt.strftime("%Y-%m")
    monthly_df = df.groupby("year_month").agg(
        revenue=("total_amount", "sum"),
        profit=("order_profit", "sum"),
        order_count=("order_id", "count"),
    ).reset_index()

    monthly_df["revenue"] = monthly_df["revenue"].round(2)
    monthly_df["profit"] = monthly_df["profit"].round(2)
    monthly_df["avg_order_value"] = (
        monthly_df["revenue"] / monthly_df["order_count"]
    ).round(2)
    monthly_df["margin_pct"] = (
        (monthly_df["profit"] / monthly_df["revenue"]) * 100
    ).round(1)

    monthly_df["mom_revenue_growth_pct"] = (
        monthly_df["revenue"].pct_change() * 100
    ).fillna(0).round(1)

    # 3. Sales Velocity (Trailing 7 Days vs Prior 7 Days)
    cutoff_today = max_date
    trailing_7_start = cutoff_today - timedelta(days=6)
    prior_7_start = trailing_7_start - timedelta(days=7)
    prior_7_end = trailing_7_start - timedelta(days=1)

    t7_rev = daily_df[
        (daily_df["order_date"] >= trailing_7_start)
        & (daily_df["order_date"] <= cutoff_today)
    ]["revenue"].sum()

    p7_rev = daily_df[
        (daily_df["order_date"] >= prior_7_start)
        & (daily_df["order_date"] <= prior_7_end)
    ]["revenue"].sum()

    wow_growth_pct = (
        round(((t7_rev - p7_rev) / p7_rev * 100), 1)
        if p7_rev > 0 else 0.0
    )

    # Trailing 30 Days vs Prior 30 Days
    trailing_30_start = cutoff_today - timedelta(days=29)
    prior_30_start = trailing_30_start - timedelta(days=30)
    prior_30_end = trailing_30_start - timedelta(days=1)

    t30_rev = daily_df[
        (daily_df["order_date"] >= trailing_30_start)
        & (daily_df["order_date"] <= cutoff_today)
    ]["revenue"].sum()

    p30_rev = daily_df[
        (daily_df["order_date"] >= prior_30_start)
        & (daily_df["order_date"] <= prior_30_end)
    ]["revenue"].sum()

    mom_30d_growth_pct = (
        round(((t30_rev - p30_rev) / p30_rev * 100), 1)
        if p30_rev > 0 else 0.0
    )

    velocity = {
        "trailing_7d_revenue": round(float(t7_rev), 2),
        "prior_7d_revenue": round(float(p7_rev), 2),
        "wow_growth_pct": wow_growth_pct,
        "trailing_30d_revenue": round(float(t30_rev), 2),
        "prior_30d_revenue": round(float(p30_rev), 2),
        "mom_30d_growth_pct": mom_30d_growth_pct,
        "velocity_status": (
            "ACCELERATING" if wow_growth_pct >= 10
            else ("DECELERATING" if wow_growth_pct <= -15 else "STABLE")
        ),
    }

    # 4. Significant Peak Days and Outliers
    top_revenue_days = (
        daily_df[daily_df["revenue"] > 0]
        .sort_values(by="revenue", ascending=False)
        .head(3)
    )

    peak_days = [
        {
            "date": row["order_date"].strftime("%Y-%m-%d"),
            "revenue": round(float(row["revenue"]), 2),
            "orders": int(row["order_count"]),
        }
        for _, row in top_revenue_days.iterrows()
    ]

    # Filter daily trends for requested window
    filtered_daily = daily_df.tail(days).copy()
    filtered_daily["date_str"] = (
        filtered_daily["order_date"].dt.strftime("%Y-%m-%d")
    )

    daily_records = [
        {
            "date": r["date_str"],
            "revenue": round(float(r["revenue"]), 2),
            "profit": round(float(r["profit"]), 2),
            "orders": int(r["order_count"]),
            "moving_avg_7d": round(float(r["rolling_7d_revenue"]), 2),
        }
        for _, r in filtered_daily.iterrows()
    ]

    return {
        "velocity": velocity,
        "monthly_trends": monthly_df.to_dict(orient="records"),
        "daily_trends": daily_records,
        "significant_events": {
            "peak_revenue_days": peak_days,
            "period_date_range": {
                "start": min_date.strftime("%Y-%m-%d"),
                "end": max_date.strftime("%Y-%m-%d"),
            },
        },
    }
