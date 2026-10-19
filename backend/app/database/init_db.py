"""
SalesLens Database Initialization Script
Creates the 'saleslens_db' database and initializes all 8 relational tables,
foreign keys, and indexes from schema.sql.
"""

import sys
from pathlib import Path
from connection import get_db_connection, get_db_config

CURRENT_DIR = Path(__file__).resolve().parent
SCHEMA_FILE = CURRENT_DIR / "schema.sql"


def initialize_database():
    """Initializes the database and runs the schema DDL statements."""
    print("=" * 70)
    print(" SalesLens Database Initialization")
    print("=" * 70)

    config = get_db_config()
    db_name = config.get("database", "saleslens_db")

    print(f"[*] Target Host: {config['host']}:{config['port']}")
    print(f"[*] User:        {config['user']}")
    print(f"[*] Database:    {db_name}")

    if not SCHEMA_FILE.exists():
        print(f"[!] ERROR: Schema file not found at: {SCHEMA_FILE}", file=sys.stderr)
        sys.exit(1)

    # Step 1: Connect to MySQL server to ensure DB exists
    print("\n[1/3] Connecting to MySQL server...")
    try:
        conn = get_db_connection(include_database=False)
    except Exception as e:
        print(f"[!] Failed to connect to MySQL server: {e}", file=sys.stderr)
        sys.exit(1)

    try:
        with conn.cursor() as cursor:
            print(f"[2/3] Creating database '{db_name}' if not exists...")
            cursor.execute(
                f"CREATE DATABASE IF NOT EXISTS `{db_name}` "
                f"CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;"
            )
            cursor.execute(f"USE `{db_name}`;")
            print(f"[+] Successfully selected database '{db_name}'.")

        conn.close()
    except Exception as e:
        print(f"[!] Error creating/selecting database: {e}", file=sys.stderr)
        conn.close()
        sys.exit(1)

    # Step 2: Connect directly to the database and execute schema DDL
    print("\n[3/3] Executing schema DDL statements...")
    conn = get_db_connection(include_database=True)

    with open(SCHEMA_FILE, "r", encoding="utf-8") as f:
        schema_sql = f.read()

    # Split commands by semicolon, ignoring empty statements and comments
    statements = []
    current_stmt = []

    for line in schema_sql.splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("--"):
            continue
        current_stmt.append(line)
        if stripped.endswith(";"):
            full_statement = "\n".join(current_stmt).strip()
            # Remove trailing semicolon
            if full_statement.endswith(";"):
                full_statement = full_statement[:-1].strip()
            if full_statement:
                statements.append(full_statement)
            current_stmt = []

    try:
        with conn.cursor() as cursor:
            for stmt in statements:
                # Skip CREATE DATABASE or USE statements since we are already inside the target DB
                upper_stmt = stmt.strip().upper()
                if upper_stmt.startswith("CREATE DATABASE") or upper_stmt.startswith("USE "):
                    continue
                cursor.execute(stmt)

        # Verify created tables
        with conn.cursor() as cursor:
            cursor.execute("SHOW TABLES;")
            tables = [list(row.values())[0] for row in cursor.fetchall()]

        print("\n" + "=" * 70)
        print(f" [SUCCESS] Database '{db_name}' initialized with {len(tables)} tables:")
        for t in sorted(tables):
            print(f"   ✓ {t}")
        print("=" * 70 + "\n")

    except Exception as e:
        print(f"[!] Error executing schema DDL: {e}", file=sys.stderr)
        sys.exit(1)
    finally:
        conn.close()


if __name__ == "__main__":
    initialize_database()
