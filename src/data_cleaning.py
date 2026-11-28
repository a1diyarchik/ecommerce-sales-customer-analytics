
import pandas as pd
from pathlib import Path

# ==========================================
# 1. PROJECT PATHS
# ==========================================

BASE_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = BASE_DIR / "data" / "raw"
PROCESSED_DIR = BASE_DIR / "data" / "processed"

PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

# ==========================================
# 2. LOAD DATA
# ==========================================

print("Loading dataset...")

df = pd.read_excel(
    RAW_DIR / "online_retail.xlsx",
    engine="openpyxl",
    dtype={"InvoiceNo": str, "StockCode": str}
)

original_rows = len(df)

# ==========================================
# 3. REMOVE DUPLICATES
# ==========================================

duplicates = df.duplicated().sum()

df = df.drop_duplicates().copy()

# ==========================================
# 4. STANDARDIZE COLUMN NAMES
# ==========================================

df = df.rename(columns={
    "InvoiceNo": "invoice_no",
    "StockCode": "stock_code",
    "Description": "description",
    "Quantity": "quantity",
    "InvoiceDate": "invoice_date",
    "UnitPrice": "unit_price",
    "CustomerID": "customer_id",
    "Country": "country"
})

# ==========================================
# 5. STANDARDIZE DATA TYPES
# ==========================================

df["invoice_no"] = (
    df["invoice_no"].astype("string").str.strip()
)

df["stock_code"] = (
    df["stock_code"].astype("string").str.strip()
)

df["invoice_date"] = pd.to_datetime(
    df["invoice_date"]
)

df["customer_id"] = df["customer_id"].astype("Int64")

df["description"] = (
    df["description"]
    .astype("string")
    .str.strip()
    .str.upper()
)

df["country"] = df["country"].str.strip()

df["country"] = df["country"].replace({
    "EIRE": "Ireland"
})

# ==========================================
# 6. HANDLE MISSING PRODUCT DESCRIPTIONS
# ==========================================

known_products = df.loc[
    df["description"].notna()
    & df["quantity"].gt(0)
    & df["unit_price"].gt(0),
    ["stock_code", "description"]
]

# Find the most common description for each product

product_names = (
    known_products
    .groupby("stock_code")["description"]
    .agg(lambda x: x.value_counts().index[0])
)

df["description"] = df["description"].fillna(
    df["stock_code"].map(product_names)
)

df["description"] = df["description"].fillna(
    "UNKNOWN PRODUCT"
)

# ==========================================
# 7. CLASSIFY TRANSACTIONS
# ==========================================

df["is_cancelled"] = (
    df["invoice_no"].str.upper().str.startswith("C")
)

# Valid paid sales
sales_mask = (
        ~df["is_cancelled"]
        & (df["quantity"] > 0)
        & (df["unit_price"] > 0)
)

# Paid returns or cancellations
returns_mask = (
        (df["quantity"] < 0)
        & (df["unit_price"] > 0)
)

# ==========================================
# 8. FEATURE ENGINEERING
# ==========================================

# Transaction line amount in GBP
df["line_amount"] = (
        df["quantity"] * df["unit_price"]
)

# Date features
df["year"] = df["invoice_date"].dt.year
df["month"] = df["invoice_date"].dt.month

df["year_month"] = (
    df["invoice_date"].dt.to_period("M").astype(str)
)

df["day_of_week"] = (
    df["invoice_date"].dt.day_name()
)

df["hour"] = df["invoice_date"].dt.hour

df["date"] = df["invoice_date"].dt.date

# ==========================================
# 9. CREATE ANALYTICAL DATASETS
# ==========================================

sales = df.loc[sales_mask].copy()

sales = sales.rename(columns={
    "line_amount": "revenue"
})

# Sales linked to identified customers
customer_sales = sales.dropna(
    subset=["customer_id"]
).copy()

# Returns and cancellations
returns = df.loc[returns_mask].copy()

returns["return_amount"] = -returns["line_amount"]


returns["return_type"] = returns["is_cancelled"].map({
    True: "Cancelled invoice",
    False: "Negative quantity adjustment"
})

# Other excluded transactions
excluded = df.loc[
    ~(sales_mask | returns_mask)
].copy()


print("\nRevenue validation:")

print("Minimum revenue:", sales["revenue"].min())

print(
    "Zero revenue records:",
    (sales["revenue"] == 0).sum()
)

print(
    "Negative revenue records:",
    (sales["revenue"] < 0).sum()
)

# ==========================================
# 10. DATA VALIDATION
# ==========================================

assert len(sales) + len(returns) + len(excluded) == len(df)

assert sales["quantity"].gt(0).all()
assert sales["unit_price"].gt(0).all()
assert sales["revenue"].gt(0).all()

assert customer_sales["customer_id"].notna().all()

# ==========================================
# 11. SAVE PROCESSED DATA
# ==========================================

datasets = {
    "clean_sales.csv": sales,
    "customer_sales.csv": customer_sales,
    "returns.csv": returns,
    "excluded_records.csv": excluded
}

for filename, dataset in datasets.items():

    dataset.to_csv(
        PROCESSED_DIR / filename,
        index=False
    )

    print(
        f"Saved: {filename} | "
        f"Rows: {len(dataset):,}"
    )

# ==========================================
# 12. DATA CLEANING SUMMARY
# ==========================================

print("\n" + "=" * 60)
print("DATA CLEANING SUMMARY")
print("=" * 60)

print(f"Original records: {original_rows:,}")
print(f"Duplicate rows removed: {duplicates:,}")
print(f"Records after deduplication: {len(df):,}")

print(f"\nValid sales records: {len(sales):,}")

print(
    f"Identified customer sales: "
    f"{len(customer_sales):,}"
)

print(
    f"Anonymous sales records: "
    f"{sales['customer_id'].isna().sum():,}"
)

print(f"Return records: {len(returns):,}")
print(f"Other excluded records: {len(excluded):,}")

# ==========================================
# 13. PRELIMINARY BUSINESS METRICS
# ==========================================

gross_sales = sales["revenue"].sum()
return_value = returns["return_amount"].sum()
net_sales = gross_sales - return_value

total_orders = sales["invoice_no"].nunique()

total_customers = (
    customer_sales["customer_id"].nunique()
)

average_order_value = (
        gross_sales / total_orders
)

identified_revenue = customer_sales["revenue"].sum()

print("\n" + "=" * 60)
print("PRELIMINARY BUSINESS METRICS")
print("=" * 60)

print(f"Gross sales: GBP {gross_sales:,.2f}")
print(f"Return value: GBP {return_value:,.2f}")
print(f"Estimated net sales: GBP {net_sales:,.2f}")
print(f"Total sales orders: {total_orders:,}")
print(f"Identified customers: {total_customers:,}")

print(
    f"Average order value: "
    f"GBP {average_order_value:,.2f}"
)

print(
    f"Identified customer revenue: "
    f"GBP {identified_revenue:,.2f}"
)

print("\nDate range:")

print("Start:", sales["invoice_date"].min())
print("End:", sales["invoice_date"].max())

print("\nFirst 5 cleaned sales records:")

print(sales.head().to_string(index=False))

print("\nData cleaning completed successfully!")
print("Processed files saved to:", PROCESSED_DIR)
