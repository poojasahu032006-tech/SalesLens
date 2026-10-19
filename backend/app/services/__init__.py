"""
SalesLens Analytics & Business Intelligence Services Package
"""

from .rfm_service import compute_rfm_segmentation
from .sales_trend_service import compute_sales_trends
from .product_profitability_service import compute_product_profitability
from .customer_analytics_service import compute_customer_analytics
from .discount_service import compute_discount_effectiveness
from .business_insights_service import generate_business_insights

__all__ = [
    "compute_rfm_segmentation",
    "compute_sales_trends",
    "compute_product_profitability",
    "compute_customer_analytics",
    "compute_discount_effectiveness",
    "generate_business_insights",
]
