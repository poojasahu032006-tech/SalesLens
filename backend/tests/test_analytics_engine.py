"""
SalesLens Phase 3 Analytics Engine Test Suite
Tests:
1. Python/Pandas Analytics Service modules directly
2. Flask REST Endpoints for all 6 analytics APIs
3. Regression check on Phase 2 core endpoints
"""

import sys
from pathlib import Path

# Add backend to Python path
BACKEND_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BACKEND_DIR))

from app import create_app
from app.services import (
    compute_rfm_segmentation,
    compute_sales_trends,
    compute_product_profitability,
    compute_customer_analytics,
    compute_discount_effectiveness,
    generate_business_insights,
)


def run_analytics_tests():
    print("=" * 80)
    print(" SalesLens Phase 3 Python Analytics Engine Verification")
    print("=" * 80)

    # -------------------------------------------------------------------------
    # Part 1: Direct Service Unit Execution (Pandas Data Processing)
    # -------------------------------------------------------------------------
    print("\n--- [PART 1] Direct Service Module Execution (Pandas Data Processing) ---")

    # 1. RFM Service
    print("\n[1/6] Running RFM Customer Segmentation...")
    rfm_result = compute_rfm_segmentation()
    assert "segments" in rfm_result, "RFM missing 'segments'"
    assert "summary" in rfm_result, "RFM missing 'summary'"
    print(f"  [PASS] Found {len(rfm_result['segments'])} segments across {rfm_result['summary']['total_customers']} customers.")
    for s in rfm_result["segments"]:
        print(f"    - {s['segment'].ljust(22)}: {s['customer_count']} customers ({s['customer_percentage']}%) | ${s['total_revenue']:,.2f} rev")

    # 2. Sales Trend Service
    print("\n[2/6] Running Sales Trend & Velocity Analysis...")
    trend_result = compute_sales_trends(days=90)
    assert "monthly_trends" in trend_result, "Trend missing 'monthly_trends'"
    assert "velocity" in trend_result, "Trend missing 'velocity'"
    print(f"  [PASS] Processed {len(trend_result['monthly_trends'])} monthly periods and {len(trend_result['daily_trends'])} daily data points.")
    vel = trend_result["velocity"]
    print(f"    - Trailing 7D Revenue: ${vel['trailing_7d_revenue']:,.2f} (WoW Growth: {vel['wow_growth_pct']}%) -> Status: {vel['velocity_status']}")

    # 3. Product Profitability Service
    print("\n[3/6] Running Product Profitability & Margin Analysis...")
    profit_result = compute_product_profitability()
    assert "top_profitable" in profit_result, "Missing 'top_profitable'"
    assert "weak_margins" in profit_result, "Missing 'weak_margins'"
    summ = profit_result["summary"]
    print(f"  [PASS] Overall Portfolio Margin: {summ['overall_profit_margin_pct']}% on ${summ['total_revenue']:,.2f} revenue.")
    top_p = profit_result["top_profitable"][0]
    print(f"    - #1 Profit Product: [{top_p['sku']}] {top_p['product_name'][:30]} (${top_p['total_profit']:,.2f} profit, {top_p['realized_margin_pct']}% margin)")

    # 4. Customer Analytics Service
    print("\n[4/6] Running Customer Analytics & Demographics...")
    cust_result = compute_customer_analytics()
    assert "city_distribution" in cust_result, "Missing 'city_distribution'"
    assert "top_customers" in cust_result, "Missing 'top_customers'"
    print(f"  [PASS] Computed metrics across {len(cust_result['city_distribution'])} cities.")
    top_city = cust_result["city_distribution"][0]
    print(f"    - Top City: {top_city['city']} (${top_city['total_revenue']:,.2f} revenue, {top_city['customer_count']} customers)")

    # 5. Discount Effectiveness Service
    print("\n[5/6] Running Discount Effectiveness & Margin Compression...")
    disc_result = compute_discount_effectiveness()
    assert "discount_tiers" in disc_result, "Missing 'discount_tiers'"
    disc_summ = disc_result["summary"]
    print(f"  [PASS] Total Discounts: ${disc_summ['total_discounts_given']:,.2f} (Discount Rate: {disc_summ['overall_discount_rate_pct']}%)")
    for t in disc_result["discount_tiers"]:
        print(f"    - {t['discount_tier'].ljust(30)}: {t['units_sold']} units | ${t['net_revenue']:,.2f} rev | {t['realized_margin_pct']}% margin")

    # 6. Business Insights & Dynamic Alerts Service
    print("\n[6/6] Generating Dynamic Business Insights & Alerts...")
    insights_result = generate_business_insights()
    assert "alerts" in insights_result, "Missing 'alerts'"
    assert "recommendations" in insights_result, "Missing 'recommendations'"
    print(f"  [PASS] Generated {insights_result['alerts_count']} real-time alerts. Business Health Score: {insights_result['business_health_score']}/100 ({insights_result['health_status']})")
    for r in insights_result["recommendations"]:
        print(f"    - [{r['priority']}] {r['headline']}: {r['detail'][:65]}...")

    # -------------------------------------------------------------------------
    # Part 2: Flask REST API Integration Endpoints Testing
    # -------------------------------------------------------------------------
    print("\n\n--- [PART 2] Flask REST API Integration Endpoints (HTTP 200 Checks) ---")

    app = create_app("development")
    client = app.test_client()

    api_endpoints = [
        ("/api/analytics/rfm", "RFM Customer Segmentation"),
        ("/api/analytics/sales-trends?days=90", "Sales Trends & Velocity"),
        ("/api/analytics/product-profitability", "Product Profitability"),
        ("/api/analytics/customer-summary", "Customer Analytics"),
        ("/api/analytics/discount-effectiveness", "Discount Effectiveness"),
        ("/api/analytics/business-insights", "Business Insights & Dynamic Alerts"),
        # Regression checks
        ("/api/health", "Health Check (Regression)"),
        ("/api/products?page=1&per_page=2", "Products List (Regression)"),
        ("/api/analytics/summary", "Analytics Summary (Regression)"),
    ]

    passed_apis = 0
    for url, desc in api_endpoints:
        res = client.get(url)
        if res.status_code == 200:
            json_body = res.get_json()
            if json_body.get("success"):
                passed_apis += 1
                print(f"  [PASS] [200 OK] GET {url.ljust(45)} ({desc})")
            else:
                print(f"  [FAIL] [200 success=False] GET {url}: {json_body}")
        else:
            print(f"  [FAIL] [Status {res.status_code}] GET {url}: {res.data.decode('utf-8', errors='ignore')}")

    print("\n" + "=" * 80)
    print(f" Analytics Engine Test Results: {passed_apis}/{len(api_endpoints)} Endpoints Passed")
    print("=" * 80)

    if passed_apis == len(api_endpoints):
        print(" [ALL TESTS PASSED] Phase 3 Python Analytics Engine is completely verified!\n")
    else:
        print(" [TESTS FAILED] Review failures above.\n")
        sys.exit(1)


if __name__ == "__main__":
    run_analytics_tests()
