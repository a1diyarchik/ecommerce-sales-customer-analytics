
import sqlite3
import pandas as pd
from pathlib import Path

# ==========================================
# 1. PROJECT PATHS
# ==========================================

BASE_DIR = Path(__file__).resolve().parent.parent

DB_PATH = BASE_DIR / "database" / "ecommerce.db"
SQL_PATH = BASE_DIR / "sql" / "analysis.sql"
OUTPUT_DIR = BASE_DIR / "sql" / "results"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# ==========================================
# 2. READ SQL QUERIES
# ==========================================

sql_text = SQL_PATH.read_text(encoding="utf-8")

queries = [
    query.strip()
    for query in sql_text.split(";")
    if query.strip()
]

titles = [
    "business_kpis",
    "monthly_sales",
    "monthly_revenue_growth",
    "top_products",
    "country_revenue",
    "top_customers",
    "repeat_purchase_rate",
    "monthly_returns",
    "shopping_activity",
    "customer_ranking",
    "pareto_analysis",
    "customer_revenue_concentration"
]

assert len(queries) == len(titles), (
    "Number of SQL queries does not match titles."
)

# ==========================================
# 3. EXECUTE SQL QUERIES
# ==========================================

with sqlite3.connect(DB_PATH) as conn:

    for i, query in enumerate(queries):

        print("\n" + "=" * 60)
        print(f"QUERY {i + 1}: {titles[i].upper()}")
        print("=" * 60)

        result = pd.read_sql_query(query, conn)

        # Display the first 15 records
        print(result.head(15).to_string(index=False))

        print(f"\nTotal result rows: {len(result):,}")

        # Save complete query results
        filename = f"{i + 1:02d}_{titles[i]}.csv"

        result.to_csv(
            OUTPUT_DIR / filename,
            index=False
        )

        print(f"Saved: {filename}")

        # Calculate Pareto threshold
        if titles[i] == "pareto_analysis":

            threshold = result[
                result["cumulative_revenue_pct"] >= 80
                ]

            if not threshold.empty:

                products_needed = (
                        threshold.index[0] + 1
                )

                total_products = len(result)

                product_share = (
                        products_needed /
                        total_products * 100
                )

                print("\nPARETO INSIGHT:")
                print(
                    f"{products_needed:,} of "
                    f"{total_products:,} products "
                    f"generate approximately 80% "
                    f"of merchandise revenue."
                )

                print(
                    f"Product share: "
                    f"{product_share:.2f}%"
                )

print("\n" + "=" * 60)
print("ALL SQL QUERIES COMPLETED SUCCESSFULLY!")
print("=" * 60)

print("Results saved to:", OUTPUT_DIR)
