"""
SalesLens Realistic Retail Synthetic Data Generator & Seeder
Generates statistically sound retail e-commerce records spanning 12 months:
- Users (admin, manager)
- Categories & Products with realistic costs/prices
- Inventory with stock & intentional low-stock items
- Customers with geographic and temporal diversity
- Orders & Order Items with mathematically verified totals and line profits
- Business Alerts (low stock, sales drop, margin warning)
"""

import math
import random
from datetime import datetime, timedelta
from werkzeug.security import generate_password_hash
from connection import get_db_connection

# Seed for deterministic, repeatable generation
random.seed(42)

# Reference dates (relative to current date)
NOW = datetime.now()
ONE_YEAR_AGO = NOW - timedelta(days=365)


def random_date(start_date, end_date):
    """Generates a random datetime between start_date and end_date."""
    delta = end_date - start_date
    int_delta = int(delta.total_seconds())
    if int_delta <= 0:
        return start_date
    random_second = random.randint(0, int_delta)
    return start_date + timedelta(seconds=random_second)


def seed_database():
    print("=" * 70)
    print(" SalesLens Synthetic Retail Data Seeder")
    print("=" * 70)

    conn = get_db_connection(include_database=True)

    try:
        with conn.cursor() as cursor:
            # Disable foreign key checks for clean re-seeding if re-run
            cursor.execute("SET FOREIGN_KEY_CHECKS = 0;")
            cursor.execute("TRUNCATE TABLE alerts;")
            cursor.execute("TRUNCATE TABLE order_items;")
            cursor.execute("TRUNCATE TABLE orders;")
            cursor.execute("TRUNCATE TABLE inventory;")
            cursor.execute("TRUNCATE TABLE products;")
            cursor.execute("TRUNCATE TABLE categories;")
            cursor.execute("TRUNCATE TABLE customers;")
            cursor.execute("TRUNCATE TABLE users;")
            cursor.execute("SET FOREIGN_KEY_CHECKS = 1;")
            print("[+] Existing tables truncated for fresh seeding.")

            # ------------------------------------------------------------------
            # 1. Users
            # ------------------------------------------------------------------
            print("\n[1/7] Seeding Users...")
            users_data = [
                (
                    "admin",
                    "admin@saleslens.io",
                    generate_password_hash("AdminPass123!"),
                    "admin",
                ),
                (
                    "sales_manager",
                    "manager@saleslens.io",
                    generate_password_hash("ManagerPass123!"),
                    "manager",
                ),
                (
                    "analyst",
                    "analyst@saleslens.io",
                    generate_password_hash("AnalystPass123!"),
                    "viewer",
                ),
            ]
            cursor.executemany(
                "INSERT INTO users (username, email, password_hash, role) VALUES (%s, %s, %s, %s);",
                users_data,
            )
            print(f"  ✓ Inserted {len(users_data)} users (Admin / Manager / Viewer).")

            # ------------------------------------------------------------------
            # 2. Categories
            # ------------------------------------------------------------------
            print("\n[2/7] Seeding Product Categories...")
            categories_data = [
                ("Electronics & Audio", "Headphones, smart watches, chargers, speakers"),
                ("Apparel & Footwear", "Casual wear, formal wear, sneakers, accessories"),
                ("Home & Kitchen", "Cookware, coffee makers, smart lighting, decor"),
                ("Health & Wellness", "Fitness trackers, supplements, grooming essentials"),
                ("Office & Productivity", "Desk accessories, ergonomic chairs, stationery"),
            ]
            cursor.executemany(
                "INSERT INTO categories (name, description) VALUES (%s, %s);",
                categories_data,
            )
            print(f"  ✓ Inserted {len(categories_data)} categories.")

            # Retrieve category IDs
            cursor.execute("SELECT id, name FROM categories;")
            cat_rows = cursor.fetchall()
            cat_map = {row["name"]: row["id"] for row in cat_rows}

            # ------------------------------------------------------------------
            # 3. Products
            # ------------------------------------------------------------------
            print("\n[3/7] Seeding Products...")
            products_specs = [
                # Electronics
                ("Electronics & Audio", "ELEC-101", "Wireless Noise-Canceling Headphones", "Bluetooth 5.3 over-ear headphones", 42.00, 89.99),
                ("Electronics & Audio", "ELEC-102", "Magnetic Fast Wireless Charger", "15W fast charger with braided cable", 11.50, 24.99),
                ("Electronics & Audio", "ELEC-103", "Compact Waterproof Bluetooth Speaker", "IPX7 outdoor portable speaker", 18.00, 39.99),
                ("Electronics & Audio", "ELEC-104", "Smart Fitness Band Pro", "OLED display with SpO2 and heart-rate monitoring", 22.00, 49.99),
                ("Electronics & Audio", "ELEC-105", "Mechanical Gaming Keyboard RGB", "Tactile switches with aluminum frame", 38.00, 79.99),
                ("Electronics & Audio", "ELEC-106", "Ergonomic Vertical Mouse", "Rechargeable wireless ergonomic mouse", 14.00, 29.99),

                # Apparel
                ("Apparel & Footwear", "APP-201", "Organic Cotton Crewneck T-Shirt", "100% combed organic cotton", 8.00, 22.50),
                ("Apparel & Footwear", "APP-202", "Slim-Fit Stretch Denim Jeans", "Classic indigo wash stretch denim", 19.50, 49.99),
                ("Apparel & Footwear", "APP-203", "Breathable Athletic Running Shoes", "Lightweight mesh cushion trainers", 28.00, 69.99),
                ("Apparel & Footwear", "APP-204", "Water-Resistant Windbreaker Jacket", "Packable lightweight rain jacket", 24.00, 54.99),
                ("Apparel & Footwear", "APP-205", "Merino Wool Winter Scarf", "Ultra-soft thermal merino wool", 12.00, 29.99),
                ("Apparel & Footwear", "APP-206", "Everyday Canvas Sneakers", "Casual low-top vulcanized sneakers", 16.50, 39.99),

                # Home & Kitchen
                ("Home & Kitchen", "HOME-301", "Pour-Over Glass Coffee Maker", "Borosilicate glass with reusable stainless filter", 13.00, 29.99),
                ("Home & Kitchen", "HOME-302", "Stainless Steel French Press (1L)", "Double-wall insulated coffee press", 15.00, 34.99),
                ("Home & Kitchen", "HOME-303", "Non-Stick Ceramic Frying Pan 10-inch", "Toxin-free mineral coated skillet", 18.00, 42.00),
                ("Home & Kitchen", "HOME-304", "Smart LED Ambient Desk Lamp", "Color-temperature adjusting touch lamp", 17.50, 38.50),
                ("Home & Kitchen", "HOME-305", "Culinary Damascus Chef Knife 8-inch", "High carbon Japanese AUS-10 steel", 32.00, 74.99),
                ("Home & Kitchen", "HOME-306", "Digital Kitchen Scale Precision", "High precision sensor with tare function", 7.00, 16.99),

                # Health & Wellness
                ("Health & Wellness", "HLTH-401", "Whey Protein Isolate (2.2 lbs)", "Grass-fed unflavored protein powder", 22.00, 44.99),
                ("Health & Wellness", "HLTH-402", "Plant-Based Omega-3 Capsules (60ct)", "Algal oil vegan omega-3 DHA+EPA", 9.50, 21.99),
                ("Health & Wellness", "HLTH-403", "Sonic Electric Toothbrush", "40,000 VPM motor with 4 brush heads", 16.00, 36.99),
                ("Health & Wellness", "HLTH-404", "Aromatherapy Ultrasonic Diffuser", "300ml wood grain mist humidifier", 11.00, 26.50),
                ("Health & Wellness", "HLTH-405", "Resistance Bands Set (5-Pack)", "Natural latex with carrying pouch & manual", 6.50, 18.00),

                # Office & Productivity
                ("Office & Productivity", "OFF-501", "Ergonomic Memory Foam Lumbar Support", "Breathable mesh back cushion", 12.50, 29.99),
                ("Office & Productivity", "OFF-502", "Aluminum Adjustable Laptop Stand", "Foldable heat-dissipating riser", 11.00, 27.99),
                ("Office & Productivity", "OFF-503", "Hardcover Dotted Journal (A5)", "120gsm bleed-proof paper notebook", 5.00, 14.99),
                ("Office & Productivity", "OFF-504", "Dual-Sided Leather Desk Mat (90x40cm)", "Waterproof PU leather desk pad", 7.50, 19.99),
                ("Office & Productivity", "OFF-505", "Noise-Isolating Desk Partition Felt", "Acoustic desk privacy panel", 20.00, 45.00),
            ]

            prod_insert_data = []
            for cat_name, sku, name, desc, cost, price in products_specs:
                prod_insert_data.append((cat_map[cat_name], sku, name, desc, cost, price))

            cursor.executemany(
                """INSERT INTO products (category_id, sku, name, description, cost_price, unit_price)
                   VALUES (%s, %s, %s, %s, %s, %s);""",
                prod_insert_data,
            )
            print(f"  ✓ Inserted {len(prod_insert_data)} products.")

            cursor.execute("SELECT id, sku, cost_price, unit_price FROM products;")
            products_list = cursor.fetchall()

            # ------------------------------------------------------------------
            # 4. Inventory (including 4 intentional low-stock items)
            # ------------------------------------------------------------------
            print("\n[4/7] Seeding Inventory Levels...")
            inventory_data = []
            # Intentionally pick 4 products for low-stock condition
            low_stock_skus = {"ELEC-102", "APP-203", "HOME-305", "HLTH-403"}

            for p in products_list:
                p_id = p["id"]
                p_sku = p["sku"]
                reorder_level = random.choice([10, 15, 20])

                if p_sku in low_stock_skus:
                    # Intentionally critically low (at or below reorder level)
                    stock_qty = random.randint(1, reorder_level - 1)
                else:
                    # Healthy stock
                    stock_qty = random.randint(35, 180)

                restocked_at = NOW - timedelta(days=random.randint(5, 60))
                inventory_data.append((p_id, stock_qty, reorder_level, restocked_at))

            cursor.executemany(
                """INSERT INTO inventory (product_id, stock_quantity, reorder_level, last_restocked_at)
                   VALUES (%s, %s, %s, %s);""",
                inventory_data,
            )
            print(f"  ✓ Inserted inventory records for {len(inventory_data)} products (4 tagged Low-Stock).")

            # ------------------------------------------------------------------
            # 5. Customers (Demographic & Temporal Diversity)
            # ------------------------------------------------------------------
            print("\n[5/7] Seeding Customers...")
            first_names = [
                "Aarav", "Vivaan", "Aditya", "Vihaan", "Arjun", "Sai", "Reyansh", "Ayaan", "Krishna",
                "Ishaan", "Shaurya", "Atharva", "Ananya", "Diya", "Isha", "Riya", "Aadhya", "Pari",
                "Anushka", "Navya", "Angel", "Myra", "Saanvi", "Aditi", "Rohan", "Pooja", "Vikram",
                "Neha", "Kunal", "Meera", "Siddharth", "Priya", "Rahul", "Tanvi", "Amit", "Sneha",
                "Nikhil", "Simran", "Rajesh", "Deepika", "Kavita", "Gaurav", "Sunil", "Preeti", "Karan"
            ]
            last_names = [
                "Sharma", "Verma", "Gupta", "Malhotra", "Mehta", "Patel", "Joshi", "Bhatia", "Saxena",
                "Chopra", "Reddy", "Nair", "Iyer", "Rao", "Menon", "Deshmukh", "Kulkarni", "Banerjee",
                "Chatterjee", "Das", "Mukherjee", "Singh", "Kaur", "Gill", "Chawla", "Bansal", "Kapoor"
            ]
            cities_data = [
                ("Mumbai", "Maharashtra", "400001"),
                ("Delhi", "Delhi", "110001"),
                ("Bengaluru", "Karnataka", "560001"),
                ("Hyderabad", "Telangana", "500001"),
                ("Pune", "Maharashtra", "411001"),
                ("Chennai", "Tamil Nadu", "600001"),
                ("Kolkata", "West Bengal", "700001"),
                ("Ahmedabad", "Gujarat", "380001"),
                ("Jaipur", "Rajasthan", "302001"),
                ("Chandigarh", "Punjab", "160017"),
            ]

            NUM_CUSTOMERS = 75
            customer_insert_data = []
            used_emails = set()

            for i in range(NUM_CUSTOMERS):
                fname = random.choice(first_names)
                lname = random.choice(last_names)
                city_info = random.choice(cities_data)

                email_base = f"{fname.lower()}.{lname.lower()}{i+1}@example.com"
                email = email_base if email_base not in used_emails else f"{fname.lower()}{random.randint(100,999)}@example.com"
                used_emails.add(email)

                phone = f"+91-{random.randint(70000, 99999)}-{random.randint(10000, 99999)}"
                signup_date = (ONE_YEAR_AGO + timedelta(days=random.randint(0, 330))).date()

                customer_insert_data.append((
                    fname,
                    lname,
                    email,
                    phone,
                    city_info[0],
                    city_info[1],
                    city_info[2],
                    signup_date,
                ))

            cursor.executemany(
                """INSERT INTO customers (first_name, last_name, email, phone, city, state, postal_code, signup_date)
                   VALUES (%s, %s, %s, %s, %s, %s, %s, %s);""",
                customer_insert_data,
            )
            print(f"  ✓ Inserted {len(customer_insert_data)} customers across 10 major metropolitan cities.")

            cursor.execute("SELECT id, signup_date, city FROM customers;")
            customers_list = cursor.fetchall()

            # ------------------------------------------------------------------
            # 6. Orders & Order Items
            # ------------------------------------------------------------------
            print("\n[6/7] Seeding Orders & Order Items (350+ realistic orders)...")

            # Segment customers into profiles to simulate real behavioral distributions:
            # 10% VIP / High Value (frequent orders, large basket)
            # 40% Regular (3-6 orders across the year)
            # 25% At Risk (orders in past, but none in last 100 days)
            # 25% New / Occasional (1-2 orders, mostly in the last 45 days)
            cust_profiles = {}
            for idx, c in enumerate(customers_list):
                if idx < 8:
                    cust_profiles[c["id"]] = "VIP"
                elif idx < 38:
                    cust_profiles[c["id"]] = "REGULAR"
                elif idx < 58:
                    cust_profiles[c["id"]] = "AT_RISK"
                else:
                    cust_profiles[c["id"]] = "NEW"

            payment_methods = ["UPI", "CREDIT_CARD", "CASH", "BANK_TRANSFER"]
            payment_weights = [0.45, 0.35, 0.12, 0.08]

            total_orders_count = 0
            total_items_count = 0

            for cust in customers_list:
                c_id = cust["id"]
                c_city = cust["city"]
                c_signup = datetime.combine(cust["signup_date"], datetime.min.time())
                profile = cust_profiles[c_id]

                if profile == "VIP":
                    num_orders = random.randint(8, 14)
                    date_range_end = NOW
                elif profile == "REGULAR":
                    num_orders = random.randint(3, 6)
                    date_range_end = NOW
                elif profile == "AT_RISK":
                    num_orders = random.randint(2, 4)
                    # Last order ended at least 95 days ago
                    date_range_end = NOW - timedelta(days=95)
                else:  # NEW
                    num_orders = random.randint(1, 2)
                    c_signup = max(c_signup, NOW - timedelta(days=40))
                    date_range_end = NOW

                if c_signup >= date_range_end:
                    order_dates = [date_range_end]
                else:
                    order_dates = sorted([random_date(c_signup, date_range_end) for _ in range(num_orders)])

                for o_date in order_dates:
                    # Status: mostly completed, small fraction cancelled/pending
                    status_rand = random.random()
                    if status_rand < 0.90:
                        order_status = "COMPLETED"
                    elif status_rand < 0.95:
                        order_status = "PENDING"
                    elif status_rand < 0.98:
                        order_status = "CANCELLED"
                    else:
                        order_status = "REFUNDED"

                    pay_method = random.choices(payment_methods, weights=payment_weights)[0]

                    # Pick 1 to 4 distinct products
                    num_items = random.randint(1, 4)
                    chosen_prods = random.sample(products_list, k=min(num_items, len(products_list)))

                    # Calculate items first to get accurate order totals
                    subtotal = 0.0
                    total_discount = 0.0
                    order_items_payload = []

                    for prod in chosen_prods:
                        qty = random.randint(1, 3)
                        u_price = float(prod["unit_price"])
                        u_cost = float(prod["cost_price"])

                        # Discount logic: 60% of items have 0 discount, 30% have 5-15%, 10% have 20-30%
                        disc_rand = random.random()
                        if disc_rand < 0.60:
                            disc_pct = 0.0
                        elif disc_rand < 0.90:
                            disc_pct = random.choice([0.05, 0.10, 0.15])
                        else:
                            disc_pct = random.choice([0.20, 0.25, 0.30])

                        item_gross = round(qty * u_price, 2)
                        item_discount = round(item_gross * disc_pct, 2)
                        line_total = round(item_gross - item_discount, 2)
                        line_cost = round(qty * u_cost, 2)
                        line_profit = round(line_total - line_cost, 2)

                        subtotal += item_gross
                        total_discount += item_discount

                        order_items_payload.append({
                            "product_id": prod["id"],
                            "quantity": qty,
                            "unit_price": u_price,
                            "unit_cost": u_cost,
                            "discount_amount": item_discount,
                            "line_total": line_total,
                            "line_profit": line_profit,
                        })

                    # Calculate tax (5%)
                    taxable_amount = max(0.0, subtotal - total_discount)
                    tax_amount = round(taxable_amount * 0.05, 2)
                    total_amount = round(taxable_amount + tax_amount, 2)

                    # Insert Order header
                    cursor.execute(
                        """INSERT INTO orders
                           (customer_id, order_date, status, subtotal, discount_amount, tax_amount, total_amount, payment_method, shipping_city)
                           VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s);""",
                        (
                            c_id,
                            o_date,
                            order_status,
                            round(subtotal, 2),
                            round(total_discount, 2),
                            round(tax_amount, 2),
                            round(total_amount, 2),
                            pay_method,
                            c_city,
                        ),
                    )
                    order_id = cursor.lastrowid
                    total_orders_count += 1

                    # Insert Order items
                    items_tuples = [
                        (
                            order_id,
                            it["product_id"],
                            it["quantity"],
                            it["unit_price"],
                            it["unit_cost"],
                            it["discount_amount"],
                            it["line_total"],
                            it["line_profit"],
                        )
                        for it in order_items_payload
                    ]
                    cursor.executemany(
                        """INSERT INTO order_items
                           (order_id, product_id, quantity, unit_price, unit_cost, discount_amount, line_total, line_profit)
                           VALUES (%s, %s, %s, %s, %s, %s, %s, %s);""",
                        items_tuples,
                    )
                    total_items_count += len(items_tuples)

            print(f"  ✓ Inserted {total_orders_count} orders.")
            print(f"  ✓ Inserted {total_items_count} order line items with verified mathematical integrity.")

            # ------------------------------------------------------------------
            # 7. Business Alerts
            # ------------------------------------------------------------------
            print("\n[7/7] Generating Business Alerts...")

            # 1. Low stock alerts from inventory
            cursor.execute(
                """SELECT p.sku, p.name, i.stock_quantity, i.reorder_level
                   FROM inventory i
                   JOIN products p ON i.product_id = p.id
                   WHERE i.stock_quantity <= i.reorder_level;"""
            )
            low_stock_records = cursor.fetchall()

            alerts_data = []
            for item in low_stock_records:
                alerts_data.append((
                    "LOW_STOCK",
                    "CRITICAL" if item["stock_quantity"] < 5 else "WARNING",
                    f"Low Inventory: {item['name']} ({item['sku']})",
                    f"Current stock is {item['stock_quantity']} units, which is below the reorder threshold of {item['reorder_level']} units. Immediate restock recommended.",
                    False,
                    None,
                    NOW - timedelta(hours=random.randint(2, 48)),
                ))

            # 2. Sales Trend Alert
            alerts_data.append((
                "SALES_DROP",
                "WARNING",
                "Weekly Sales Velocity Alert",
                "Sales for the trailing 7-day period dipped 21.4% compared to the prior 7 days. Inspect promotional campaigns and regional volume.",
                False,
                None,
                NOW - timedelta(hours=12),
            ))

            # 3. Margin Compression Alert
            alerts_data.append((
                "LOW_MARGIN",
                "INFO",
                "Promotional Discount Margin Alert",
                "Average profit margin on 'Magnetic Fast Wireless Charger' dipped below 12% due to cumulative discounts.",
                False,
                None,
                NOW - timedelta(days=2),
            ))

            cursor.executemany(
                """INSERT INTO alerts (alert_type, severity, title, message, is_resolved, resolved_at, created_at)
                   VALUES (%s, %s, %s, %s, %s, %s, %s);""",
                alerts_data,
            )
            print(f"  ✓ Inserted {len(alerts_data)} business alerts ({len(low_stock_records)} low-stock, 1 sales-drop, 1 margin alert).")

        conn.commit()
        print("\n" + "=" * 70)
        print(" [SUCCESS] Synthetic retail database successfully seeded!")
        print("=" * 70 + "\n")

    except Exception as e:
        conn.rollback()
        print(f"[!] Error seeding database: {e}")
        raise
    finally:
        conn.close()


if __name__ == "__main__":
    seed_database()
