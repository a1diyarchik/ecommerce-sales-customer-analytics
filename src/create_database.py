
import sqlite3
import pandas as pd
from pathlib import Path

# ==========================================
# 1. PROJECT PATHS
# ==========================================

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data" / "processed"
DB_DIR = BASE_DIR / "database"

DB_DIR.mkdir(parents=True, exist_ok=True)

DB_PATH = DB_DIR / "ecommerce.db"

# ==========================================
# 2. LOAD PROCESSED DATA
# ==========================================

sales = pd.read_csv(
    DATA_DIR / "clean_sales.csv",
    dtype={
        "invoice_no": str,
        "stock_code": str,
        "customer_id": "Int64"
    }
)

returns = pd.read_csv(
    DATA_DIR / "returns.csv",
    dtype={
        "invoice_no": str,
        "stock_code": str,
        "customer_id": "Int64"
    }
)

excluded = pd.read_csv(
    DATA_DIR / "excluded_records.csv",
    dtype={
        "invoice_no": str,
        "stock_code": str,
        "customer_id": "Int64"
    }
)

# Identify likely merchandise items
sales["is_merchandise"] = (
    sales["stock_code"]
    .str.fullmatch(r"\d{5}[A-Za-z]*", na=False)
    .astype(int)
)

# ==========================================
# 3. CREATE DATABASE
# ==========================================

conn = sqlite3.connect(DB_PATH)

tables = {
    "sales": sales,
    "returns": returns,
    "excluded_records": excluded
}

for name, dataset in tables.items():

    dataset.to_sql(
        name,
        conn,
        if_exists="replace",
        index=False
    )

    print(
        f"Table created: {name} | "
        f"Rows: {len(dataset):,}"
    )

# ==========================================
# 4. CREATE INDEXES
# ==========================================

conn.executescript("""
                   CREATE INDEX IF NOT EXISTS idx_sales_invoice
                       ON sales(invoice_no);

                   CREATE INDEX IF NOT EXISTS idx_sales_customer
                       ON sales(customer_id);

                   CREATE INDEX IF NOT EXISTS idx_sales_product
                       ON sales(stock_code);

                   CREATE INDEX IF NOT EXISTS idx_sales_country
                       ON sales(country);

                   CREATE INDEX IF NOT EXISTS idx_sales_month
                       ON sales(year_month);

                   CREATE INDEX IF NOT EXISTS idx_returns_month
                       ON returns(year_month);
                   """)

# ==========================================
# 5. CREATE ANALYTICAL VIEWS
# ==========================================

conn.executescript("""
                   DROP VIEW IF EXISTS customer_sales;
                   DROP VIEW IF EXISTS order_summary;

                   CREATE VIEW customer_sales AS
                   SELECT *
                   FROM sales
                   WHERE customer_id IS NOT NULL;

                   CREATE VIEW order_summary AS
                   SELECT
                       invoice_no,
                       MIN(invoice_date) AS invoice_date,
                       SUM(quantity) AS total_quantity,
                       SUM(revenue) AS order_value,
                       COUNT(*) AS line_items
                   FROM sales
                   GROUP BY invoice_no;
                   """)

conn.commit()

# ==========================================
# 6. VALIDATE DATABASE
# ==========================================

objects = pd.read_sql_query("""
                            SELECT name, type
                            FROM sqlite_master
                            WHERE type IN ('table', 'view')
                            ORDER BY type, name;
                            """, conn)

print("\nDatabase structure:")
print(objects.to_string(index=False))

print("\nDatabase validation:")

for name in [
    "sales",
    "returns",
    "excluded_records",
    "customer_sales",
    "order_summary"
]:

    count = conn.execute(
        f"SELECT COUNT(*) FROM {name}"
    ).fetchone()[0]

    print(f"{name}: {count:,} records")

conn.close()

print("\nDatabase created successfully!")
print("Database location:", DB_PATH)
