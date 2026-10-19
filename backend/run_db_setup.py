"""
SalesLens Automated Database Setup Pipeline
Executes the full Phase 1 sequence:
1. Validates connection and credentials from .env / environment
2. Initializes database & tables (init_db)
3. Seeds realistic retail data (seed_data)
4. Executes full verification and KPI checks (verify_db)
"""

import os
import sys
from pathlib import Path

# Add app/database to Python path
CURRENT_DIR = Path(__file__).resolve().parent
DB_DIR = CURRENT_DIR / "app" / "database"
sys.path.insert(0, str(DB_DIR))

from connection import get_db_connection, get_db_config
from init_db import initialize_database
from seed_data import seed_database
from verify_db import run_verification


def main():
    print("=" * 80)
    print(" SalesLens — Phase 1 Database Setup & Seeding Pipeline")
    print("=" * 80)

    config = get_db_config()
    password_set = bool(config.get("password"))

    print(f"[*] MySQL Host:     {config['host']}:{config['port']}")
    print(f"[*] MySQL User:     {config['user']}")
    print(f"[*] MySQL Database: {config['database']}")
    print(f"[*] Password Set:   {'Yes (configured via environment/.env)' if password_set else 'No (empty password)'}")

    # Check connection
    try:
        conn = get_db_connection(include_database=False)
        conn.close()
        print("[✓] MySQL Server connection successful.\n")
    except Exception as e:
        print("\n" + "!" * 80, file=sys.stderr)
        print(" [CONNECTION FAILED]", file=sys.stderr)
        print(" Could not authenticate to local MySQL Server.", file=sys.stderr)
        print(" Please ensure your MySQL password is set in backend/.env: ", file=sys.stderr)
        print("   DB_PASSWORD=your_actual_mysql_password", file=sys.stderr)
        print(" or in your environment: ", file=sys.stderr)
        print("   $env:DB_PASSWORD=\"your_actual_mysql_password\"", file=sys.stderr)
        print("!" * 80 + "\n", file=sys.stderr)
        sys.exit(1)

    # 1. Initialize
    initialize_database()

    # 2. Seed Data
    seed_database()

    # 3. Verify
    run_verification()


if __name__ == "__main__":
    main()
