
"""
RFM Customer Segmentation Service
Computes Recency, Frequency, Monetary metrics using Pandas
and assigns customers into explainable, rule-based segments:
- High Value Customer
- Regular Customer
- New Customer
- At Risk Customer
"""

from datetime import datetime
import pandas as pd
from ..database.db_utils import execute_query


def compute_rfm_segmentation(cursor=None):
    """
    Computes RFM scores and rule-based segmentation across all customers.

    :param cursor: Optional existing database cursor for connection reuse.
    :return: dict with segment breakdown, distribution metrics,
             and detailed customer records.
    """
    # 1. Fetch transactional data from MySQL
    sql = """
        SELECT
            c.id AS customer_id,
            CONCAT(c.first_name, ' ', c.last_name) AS customer_name,
            c.email,
            c.city,
            c.signup_date,
            o.id AS order_id,
            o.order_date,
            o.total_amount,
            o.status
        FROM customers c
        LEFT JOIN orders o ON c.id = o.customer_id AND o.status = 'COMPLETED';
    """

    # Reuse the supplied cursor when available.
    rows = execute_query(sql, cursor=cursor)

    if not rows:
        return {
            "summary": {},
            "segments": [],
            "customers": [],
        }

    df = pd.DataFrame(rows)

    # Reference date: latest order timestamp or current date
    if df["order_date"].dropna().empty:
        reference_date = pd.Timestamp.now()
    else:
        reference_date = pd.to_datetime(df["order_date"].dropna()).max()

    # 2. Group by customer to calculate Recency, Frequency, Monetary
    def calculate_customer_rfm(group):
        completed_orders = group.dropna(subset=["order_id"])
        frequency = len(completed_orders)
        monetary = (
            completed_orders["total_amount"].astype(float).sum()
            if frequency > 0 else 0.0
        )

        if frequency > 0:
            last_order = pd.to_datetime(completed_orders["order_date"]).max()
            first_order = pd.to_datetime(completed_orders["order_date"]).min()
            recency_days = (reference_date - last_order).days
            days_since_first = (reference_date - first_order).days
        else:
            recency_days = 999
            days_since_first = 999
            last_order = None
            first_order = None

        return pd.Series({
            "customer_name": group["customer_name"].iloc[0],
            "email": group["email"].iloc[0],
            "city": group["city"].iloc[0],
            "signup_date": group["signup_date"].iloc[0],
            "frequency": frequency,
            "monetary": round(monetary, 2),
            "recency_days": recency_days,
            "days_since_first": days_since_first,
            "last_order_date": (
                last_order.isoformat() if last_order is not None else None
            ),
            "first_order_date": (
                first_order.isoformat() if first_order is not None else None
            ),
            "avg_order_value": (
                round(monetary / frequency, 2) if frequency > 0 else 0.0
            ),
        })

    rfm_df = (
        df.groupby("customer_id", group_keys=False)
        .apply(calculate_customer_rfm)
        .reset_index()
    )

    # 3. Determine Dynamic Cutoffs for Spend
    monetary_75th = (
        rfm_df["monetary"].quantile(0.75)
        if len(rfm_df) > 0 else 500.0
    )
    high_value_threshold = max(monetary_75th, 800.0)

    # 4. Apply Explainable Segmentation Rules
    def assign_segment(row):
        freq = row["frequency"]
        spend = row["monetary"]
        recency = row["recency_days"]
        days_first = row["days_since_first"]

        if freq == 0:
            return "Inactive / No Orders"

        if spend >= high_value_threshold or freq >= 7:
            if recency > 120:
                return "At Risk Customer"
            return "High Value Customer"

        if recency > 90:
            return "At Risk Customer"

        if days_first <= 45 and freq <= 2:
            return "New Customer"

        if freq >= 2 and recency <= 90:
            return "Regular Customer"

        if recency <= 60:
            return "New Customer"

        return "Regular Customer"

    rfm_df["segment"] = rfm_df.apply(assign_segment, axis=1)

    # 5. Segment Summary & Distributions
    total_customers = len(rfm_df)
    total_monetary = rfm_df["monetary"].sum()

    segment_group = rfm_df.groupby("segment")
    segment_summary = []

    segment_colors = {
        "High Value Customer": "#10B981",
        "Regular Customer": "#3B82F6",
        "New Customer": "#F59E0B",
        "At Risk Customer": "#EF4444",
        "Inactive / No Orders": "#6B7280",
    }

    segment_descriptions = {
        "High Value Customer": "Top spenders and most frequent repeat buyers driving majority profit.",
        "Regular Customer": "Consistent repeat purchasers with steady engagement in the last 90 days.",
        "New Customer": "Recently acquired customers with 1-2 orders in the last 45 days.",
        "At Risk Customer": "Previously active customers who haven't placed an order in over 90 days.",
        "Inactive / No Orders": "Registered accounts that have never completed a purchase.",
    }

    for seg_name, group in segment_group:
        count = len(group)
        seg_revenue = round(float(group["monetary"].sum()), 2)
        rev_share = (
            round((seg_revenue / total_monetary * 100), 1)
            if total_monetary > 0 else 0.0
        )
        cust_share = (
            round((count / total_customers * 100), 1)
            if total_customers > 0 else 0.0
        )

        segment_summary.append({
            "segment": seg_name,
            "description": segment_descriptions.get(seg_name, ""),
            "color": segment_colors.get(seg_name, "#6B7280"),
            "customer_count": count,
            "customer_percentage": cust_share,
            "total_revenue": seg_revenue,
            "revenue_percentage": rev_share,
            "avg_order_value": (
                round(float(group["avg_order_value"].mean()), 2)
                if count > 0 else 0.0
            ),
            "avg_recency_days": (
                round(float(group["recency_days"].mean()), 1)
                if count > 0 else 0.0
            ),
            "avg_frequency": (
                round(float(group["frequency"].mean()), 1)
                if count > 0 else 0.0
            ),
        })

    segment_summary.sort(
        key=lambda s: s["total_revenue"],
        reverse=True
    )

    # Top customer list sorted by monetary spend
    top_customers = (
        rfm_df.sort_values(by="monetary", ascending=False)
        .head(50)
        .to_dict(orient="records")
    )

    return {
        "summary": {
            "total_customers": total_customers,
            "total_revenue": round(float(total_monetary), 2),
            "high_value_threshold": round(float(high_value_threshold), 2),
            "reference_date": reference_date.strftime("%Y-%m-%d"),
        },
        "segments": segment_summary,
        "customers": top_customers,
    }
