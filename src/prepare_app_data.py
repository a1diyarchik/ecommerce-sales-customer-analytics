
from pathlib import Path

import pandas as pd
import numpy as np
import json
import shutil

BASE_DIR = Path(__file__).resolve().parent.parent
PROCESSED_DIR = BASE_DIR / "data" / "processed"
APP_DATA_DIR = BASE_DIR / "app_data"

APP_DATA_DIR.mkdir(parents=True, exist_ok=True)

print("Preparing Streamlit application datasets...")

# ============================================================
# 1. LOAD PROCESSED DATA
# ============================================================

sales = pd.read_csv(
    PROCESSED_DIR / "clean_sales.csv",
    dtype={
        "invoice_no": str,
        "stock_code": str,
        "customer_id": str
    }
)

returns = pd.read_csv(
    PROCESSED_DIR / "returns.csv",
    dtype={"invoice_no": str, "stock_code": str}
)

customers = sales[
    sales["customer_id"].notna()
    & sales["customer_id"].fillna("").str.strip().ne("")
    ].copy()

sales["invoice_date"] = pd.to_datetime(
    sales["invoice_date"]
)

returns["invoice_date"] = pd.to_datetime(
    returns["invoice_date"]
)

# ============================================================
# 2. SAVE FUNCTION
# ============================================================

def save_csv(df, filename):
    path = APP_DATA_DIR / filename
    df.to_csv(path, index=False)

    print(
        f"Saved: {filename} | "
        f"Rows: {len(df):,}"
    )


# ============================================================
# 3. BUSINESS KPIs
# ============================================================

gross_revenue = sales["revenue"].sum()
return_value = returns["return_amount"].sum()
total_orders = sales["invoice_no"].nunique()
total_customers = customers["customer_id"].nunique()

customer_orders = customers.groupby(
    "customer_id"
)["invoice_no"].nunique()

repeat_customers = (customer_orders > 1).sum()

metrics = {
    "gross_revenue": float(gross_revenue),
    "return_value": float(return_value),
    "net_revenue": float(gross_revenue - return_value),
    "total_orders": int(total_orders),
    "total_customers": int(total_customers),
    "total_units": int(sales["quantity"].sum()),
    "average_order_value": float(
        gross_revenue / total_orders
    ),
    "repeat_customers": int(repeat_customers),
    "repeat_purchase_rate": float(
        repeat_customers / total_customers
    ),
    "return_value_rate": float(
        return_value / gross_revenue
    ),
    "identified_customer_revenue": float(
        customers["revenue"].sum()
    ),
    "start_date": str(sales["invoice_date"].min()),
    "end_date": str(sales["invoice_date"].max())
}

with open(
        APP_DATA_DIR / "business_metrics.json",
        "w",
        encoding="utf-8"
) as file:
    json.dump(metrics, file, indent=4)

print("Saved: business_metrics.json")

# ============================================================
# 4. MONTHLY PERFORMANCE
# ============================================================

monthly_sales = (
    sales.groupby("year_month")
    .agg(
        revenue=("revenue", "sum"),
        orders=("invoice_no", "nunique"),
        units=("quantity", "sum")
    )
    .reset_index()
)

monthly_returns = (
    returns.groupby("year_month")
    .agg(
        return_value=("return_amount", "sum")
    )
    .reset_index()
)

monthly = monthly_sales.merge(
    monthly_returns,
    on="year_month",
    how="left"
)

monthly["return_value"] = (
    monthly["return_value"].fillna(0)
)

monthly["net_revenue"] = (
        monthly["revenue"] - monthly["return_value"]
)

monthly["average_order_value"] = (
        monthly["revenue"] / monthly["orders"]
)

monthly["return_value_rate"] = (
        monthly["return_value"] / monthly["revenue"]
)

monthly = monthly.sort_values("year_month")

save_csv(monthly, "monthly_performance.csv")

# ============================================================
# 5. COUNTRY PERFORMANCE
# ============================================================

country_performance = (
    sales.groupby("country")
    .agg(
        revenue=("revenue", "sum"),
        orders=("invoice_no", "nunique"),
        units=("quantity", "sum"),
        customers=("customer_id", "nunique")
    )
    .reset_index()
)

country_performance["revenue_share"] = (
        country_performance["revenue"] / gross_revenue
)

country_performance["average_order_value"] = (
        country_performance["revenue"]
        / country_performance["orders"]
)

country_performance = country_performance.sort_values(
    "revenue",
    ascending=False
)

save_csv(
    country_performance,
    "country_performance.csv"
)

# ============================================================
# 6. PRODUCT PERFORMANCE
# ============================================================

# Merchandise stock-code heuristic

products = sales[
    sales["stock_code"].str.fullmatch(
        r"[0-9]{5}[A-Za-z]*",
        na=False
    )
].copy()

product_performance = (
    products.groupby("stock_code")
    .agg(
        product_name=("description", "min"),
        revenue=("revenue", "sum"),
        units=("quantity", "sum"),
        orders=("invoice_no", "nunique")
    )
    .reset_index()
)

product_performance["product_label"] = (
        product_performance["product_name"].fillna("Unknown")
        + " ["
        + product_performance["stock_code"]
        + "]"
)

product_performance = (
    product_performance.sort_values(
        "revenue",
        ascending=False
    )
)

save_csv(
    product_performance,
    "product_performance.csv"
)

# ============================================================
# 7. SHOPPING ACTIVITY
# ============================================================

shopping_activity = (
    sales.groupby(["day_of_week", "hour"])
    .agg(
        revenue=("revenue", "sum"),
        orders=("invoice_no", "nunique"),
        units=("quantity", "sum")
    )
    .reset_index()
)

save_csv(
    shopping_activity,
    "shopping_activity.csv"
)

# ============================================================
# 8. ORDER VALUE DISTRIBUTION
# ============================================================

order_values = (
    sales.groupby("invoice_no")["revenue"]
    .sum()
)

bins = [
    0, 50, 100, 200, 500,
    1000, 2000, 5000, np.inf
]

labels = [
    "0-50",
    "50-100",
    "100-200",
    "200-500",
    "500-1000",
    "1000-2000",
    "2000-5000",
    "5000+"
]

distribution = (
    pd.cut(
        order_values,
        bins=bins,
        labels=labels,
        include_lowest=True,
        right=False
    )
    .value_counts(sort=False)
    .rename_axis("order_value_range")
    .reset_index(name="orders")
)

save_csv(
    distribution,
    "order_value_distribution.csv"
)

# ============================================================
# 9. RFM AND COHORT DATASETS
# ============================================================

files_to_copy = [
    "rfm_summary.csv",
    "cohort_retention_long.csv",
    "cohort_retention_matrix.csv",
    "cohort_counts.csv",
    "cohort_summary.csv",
    "retention_curve.csv"
]

for filename in files_to_copy:

    source = PROCESSED_DIR / filename
    destination = APP_DATA_DIR / filename

    if not source.exists():
        raise FileNotFoundError(source)

    shutil.copy2(source, destination)

    print(f"Copied: {filename}")

# ============================================================
# 10. DATA VALIDATION
# ============================================================

assert np.isclose(
    monthly["revenue"].sum(),
    gross_revenue
)

assert np.isclose(
    monthly["return_value"].sum(),
    return_value
)

assert np.isclose(
    country_performance["revenue"].sum(),
    gross_revenue
)

assert distribution["orders"].sum() == total_orders

# ============================================================
# 11. FINAL SUMMARY
# ============================================================

print("\n" + "=" * 60)
print("STREAMLIT DATA PREPARATION SUMMARY")
print("=" * 60)

print(f"Gross Revenue: GBP {gross_revenue:,.2f}")
print(f"Net Revenue: GBP {metrics['net_revenue']:,.2f}")
print(f"Total Orders: {total_orders:,}")
print(f"Total Customers: {total_customers:,}")
print(f"Repeat Customers: {repeat_customers:,}")

print(
    f"Repeat Purchase Rate: "
    f"{metrics['repeat_purchase_rate']:.2%}"
)

print(
    f"Return Value Rate: "
    f"{metrics['return_value_rate']:.2%}"
)

print("\nGenerated files:")

total_size = 0

for path in sorted(APP_DATA_DIR.iterdir()):

    if path.is_file():
        size = path.stat().st_size
        total_size += size

        print(
            f"{path.name:<35} "
            f"{size / 1024:,.2f} KB"
        )

print(
    f"\nTotal application data size: "
    f"{total_size / 1024 / 1024:.2f} MB"
)

print("\nData validation passed!")
print("Streamlit data preparation completed successfully!")
