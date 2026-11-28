
import pandas as pd
from pathlib import Path

# Define project paths
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_PATH = BASE_DIR / "data" / "raw" / "online_retail.xlsx"

# Load the dataset
print("Loading Online Retail dataset...")

df = pd.read_excel(
    DATA_PATH,
    engine="openpyxl",
    dtype={"InvoiceNo": str, "StockCode": str}
)

# ==========================================
# 1. GENERAL DATASET INFORMATION
# ==========================================

print("\n" + "=" * 60)
print("ONLINE RETAIL DATASET INSPECTION")
print("=" * 60)

print("\nDataset shape:")
print(df.shape)

print("\nColumn names:")
print(df.columns.tolist())

print("\nFirst 5 rows:")
print(df.head().to_string(index=False))

print("\nData types:")
print(df.dtypes)

# ==========================================
# 2. MISSING VALUES
# ==========================================

missing = pd.DataFrame({
    "Missing values": df.isnull().sum(),
    "Missing percentage": (
            df.isnull().mean() * 100
    ).round(2)
})

print("\nMissing values analysis:")
print(missing)

# ==========================================
# 3. DUPLICATE RECORDS
# ==========================================

print("\nDuplicate rows:")
print(df.duplicated().sum())

# ==========================================
# 4. DATASET COVERAGE
# ==========================================

print("\nDate range:")
print("Start:", df["InvoiceDate"].min())
print("End:", df["InvoiceDate"].max())

print("\nUnique countries:")
print(df["Country"].nunique())

print("\nUnique customers:")
print(df["CustomerID"].nunique())

print("\nUnique invoices:")
print(df["InvoiceNo"].nunique())

print("\nUnique product codes:")
print(df["StockCode"].nunique())

# ==========================================
# 5. TRANSACTION QUALITY
# ==========================================

cancelled = df[
    df["InvoiceNo"].str.startswith("C", na=False)
]

print("\nCancellation and data quality analysis:")

print(
    "Cancelled transaction rows:",
    len(cancelled)
)

print(
    "Unique cancelled invoices:",
    cancelled["InvoiceNo"].nunique()
)

print(
    "Negative quantity rows:",
    (df["Quantity"] < 0).sum()
)

print(
    "Zero quantity rows:",
    (df["Quantity"] == 0).sum()
)

print(
    "Zero unit price rows:",
    (df["UnitPrice"] == 0).sum()
)

print(
    "Negative unit price rows:",
    (df["UnitPrice"] < 0).sum()
)

# ==========================================
# 6. DESCRIPTIVE STATISTICS
# ==========================================

print("\nDescriptive statistics:")
print(
    df[["Quantity", "UnitPrice"]]
    .describe()
    .round(2)
)

# ==========================================
# 7. GEOGRAPHICAL DISTRIBUTION
# ==========================================

print("\nTop 10 countries by transaction rows:")
print(df["Country"].value_counts().head(10))

print("\nTop 10 products by transaction rows:")
print(df["Description"].value_counts().head(10))

print("\n" + "=" * 60)
print("DATA INSPECTION COMPLETED SUCCESSFULLY!")
print("=" * 60)
