"""
SalesLens API Smoke & Integration Tests
Uses Flask's test_client to verify all Phase 2 endpoints against the running MySQL database.
"""

import sys
from pathlib import Path

# Add backend to Python path
BACKEND_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BACKEND_DIR))

from app import create_app


def run_tests():
    print("=" * 80)
    print(" Running SalesLens Phase 2 REST API Verification Tests")
    print("=" * 80)

    app = create_app("development")
    client = app.test_client()

    tests_passed = 0
    total_tests = 0

    endpoints_to_test = [
        ("/api/health", "Health Check"),
        ("/api/products?page=1&per_page=5", "Products List (Paginated)"),
        ("/api/products/top-selling?limit=3", "Top Selling Products"),
        ("/api/categories", "Categories List"),
        ("/api/customers?page=1&per_page=5", "Customers List (Paginated)"),
        ("/api/customers/top?limit=3", "Top Customers"),
        ("/api/orders?page=1&per_page=5", "Orders List (Paginated)"),
        ("/api/inventory/summary", "Inventory Summary"),
        ("/api/inventory/low-stock", "Low-Stock Items"),
        ("/api/alerts?is_resolved=false", "Active Alerts"),
        ("/api/analytics/summary", "Analytics Executive Summary"),
        ("/api/analytics/sales-by-city", "City-wise Sales"),
    ]

    for endpoint, label in endpoints_to_test:
        total_tests += 1
        print(f"\n[{total_tests}/{len(endpoints_to_test)}] Testing {label}: GET {endpoint}")
        res = client.get(endpoint)

        if res.status_code == 200:
            json_data = res.get_json()
            if json_data.get("success"):
                tests_passed += 1
                data = json_data.get("data")
                sample_info = ""
                if isinstance(data, list):
                    sample_info = f"({len(data)} items returned)"
                elif isinstance(data, dict):
                    sample_info = f"({len(data.keys())} keys returned)"
                print(f"  [PASS] [200 OK] {sample_info}")
            else:
                print(f"  [FAIL] [200 with success=False]: {json_data}")
        else:
            print(f"  [FAIL] [Status {res.status_code}]: {res.data.decode('utf-8', errors='ignore')}")

    print("\n" + "=" * 80)
    print(f" Test Results: {tests_passed}/{total_tests} Tests Passed")
    print("=" * 80)

    if tests_passed == total_tests:
        print(" [ALL TESTS PASSED] Phase 2 REST API endpoints are functional and verified!\n")
    else:
        print(" [TESTS FAILED] Some endpoints failed. Review errors above.\n")
        sys.exit(1)


if __name__ == "__main__":
    run_tests()
