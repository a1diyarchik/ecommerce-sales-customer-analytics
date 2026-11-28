
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

from pathlib import Path
from matplotlib.ticker import PercentFormatter

# ==========================================
# 1. PROJECT PATHS
# ==========================================

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data" / "processed"
OUTPUT_DIR = BASE_DIR / "visualizations"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# ==========================================
# 2. LOAD CUSTOMER SALES
# ==========================================

sales = pd.read_csv(
    DATA_DIR / "customer_sales.csv",
    dtype={
        "invoice_no": str,
        "stock_code": str,
        "customer_id": "Int64"
    },
    parse_dates=["invoice_date"]
)

# Exclude incomplete December 2011
# to ensure comparable monthly periods.

sales = sales[
    sales["invoice_date"] < "2011-12-01"
    ].copy()

print("Transactions:", f"{len(sales):,}")
print("Customers:", sales["customer_id"].nunique())

# ==========================================
# 3. ASSIGN COHORT MONTH
# ==========================================

sales["invoice_month"] = (
    sales["invoice_date"].dt.to_period("M")
)

sales["cohort_month"] = (
    sales.groupby("customer_id")["invoice_month"]
    .transform("min")
)

# ==========================================
# 4. CALCULATE COHORT INDEX
# ==========================================

sales["cohort_index"] = (
        (
                sales["invoice_month"].dt.year
                - sales["cohort_month"].dt.year
        ) * 12
        + (
                sales["invoice_month"].dt.month
                - sales["cohort_month"].dt.month
        )
)

# ==========================================
# 5. COUNT ACTIVE CUSTOMERS
# ==========================================

cohort_data = sales.groupby([
    "cohort_month",
    "cohort_index"
]).agg(
    active_customers=("customer_id", "nunique"),
    revenue=("revenue", "sum"),
    orders=("invoice_no", "nunique")
).reset_index()

# Create cohort count matrix

cohort_counts = cohort_data.pivot(
    index="cohort_month",
    columns="cohort_index",
    values="active_customers"
).sort_index()

# ==========================================
# 6. HANDLE OBSERVATION PERIODS
# ==========================================

last_month = sales["invoice_month"].max()

max_index = (
        last_month.ordinal
        - cohort_counts.index.min().ordinal
)

cohort_counts = cohort_counts.reindex(
    columns=range(max_index + 1)
)

# Observed months without purchases = 0
# Future or unobserved months = NaN

for cohort in cohort_counts.index:

    available_months = (
            last_month.ordinal - cohort.ordinal
    )

    for month in cohort_counts.columns:

        if month <= available_months:

            if pd.isna(
                    cohort_counts.loc[cohort, month]
            ):
                cohort_counts.loc[cohort, month] = 0

        else:

            cohort_counts.loc[cohort, month] = np.nan

# ==========================================
# 7. CALCULATE RETENTION RATE
# ==========================================

cohort_sizes = cohort_counts[0]

retention = cohort_counts.div(
    cohort_sizes,
    axis=0
)

# ==========================================
# 8. CREATE POWER BI DATASET
# ==========================================

records = []

for cohort in cohort_counts.index:

    for month in cohort_counts.columns:

        active = cohort_counts.loc[cohort, month]

        # Skip unobserved periods
        if pd.isna(active):
            continue

        records.append({
            "cohort_month": str(cohort),
            "activity_month": str(cohort + month),
            "cohort_index": month,
            "cohort_size": int(cohort_sizes.loc[cohort]),
            "active_customers": int(active),
            "retention_rate": (
                    active / cohort_sizes.loc[cohort]
            )
        })

retention_long = pd.DataFrame(records)

# Add revenue and order information

cohort_data["cohort_month"] = (
    cohort_data["cohort_month"].astype(str)
)

retention_long = retention_long.merge(
    cohort_data[[
        "cohort_month",
        "cohort_index",
        "revenue",
        "orders"
    ]],
    on=["cohort_month", "cohort_index"],
    how="left",
    validate="one_to_one"
)

retention_long[["revenue", "orders"]] = (
    retention_long[["revenue", "orders"]]
    .fillna(0)
)

retention_long["orders"] = (
    retention_long["orders"].astype(int)
)

# ==========================================
# 9. WEIGHTED RETENTION BY MONTH
# ==========================================

retention_curve = retention_long.groupby(
    "cohort_index"
).agg(
    eligible_customers=("cohort_size", "sum"),
    active_customers=("active_customers", "sum"),
    observed_cohorts=("cohort_month", "nunique")
).reset_index()

retention_curve["retention_rate"] = (
        retention_curve["active_customers"]
        / retention_curve["eligible_customers"]
)

# ==========================================
# 10. COHORT ACQUISITION SUMMARY
# ==========================================

cohort_summary = cohort_sizes.rename(
    "new_customers"
).reset_index()

cohort_summary["cohort_month"] = (
    cohort_summary["cohort_month"].astype(str)
)

cohort_summary["new_customers"] = (
    cohort_summary["new_customers"].astype(int)
)

# ==========================================
# 11. DATA VALIDATION
# ==========================================

assert retention[0].eq(1).all()

assert retention_long[
    "retention_rate"
].between(0, 1).all()

assert cohort_sizes.sum() == (
    sales["customer_id"].nunique()
)

assert not retention_long.duplicated(
    subset=["cohort_month", "cohort_index"]
).any()

assert np.isclose(
    retention_long["revenue"].sum(),
    sales["revenue"].sum()
)

# ==========================================
# 12. SAVE RESULTS
# ==========================================

cohort_counts.to_csv(
    DATA_DIR / "cohort_counts.csv"
)

retention.to_csv(
    DATA_DIR / "cohort_retention_matrix.csv"
)

retention_long.to_csv(
    DATA_DIR / "cohort_retention_long.csv",
    index=False
)

retention_curve.to_csv(
    DATA_DIR / "retention_curve.csv",
    index=False
)

cohort_summary.to_csv(
    DATA_DIR / "cohort_summary.csv",
    index=False
)

print("\nCohort datasets saved successfully!")

# ==========================================
# 13. VISUALIZATION SETTINGS
# ==========================================

sns.set_theme(style="whitegrid")


def save_chart(filename):

    plt.tight_layout()

    plt.savefig(
        OUTPUT_DIR / filename,
        dpi=300,
        bbox_inches="tight"
    )

    plt.close()

    print(f"Chart saved: {filename}")


# ==========================================
# 14. COHORT RETENTION HEATMAP
# ==========================================

plt.figure(figsize=(15, 9))

sns.heatmap(
    retention,
    annot=True,
    fmt=".0%",
    cmap="YlGnBu",
    vmin=0,
    vmax=1,
    linewidths=0.6,
    mask=retention.isna(),
    cbar_kws={"label": "Retention Rate"}
)

plt.title("Monthly Customer Cohort Retention")
plt.xlabel("Months Since First Purchase")
plt.ylabel("First Observed Purchase Month")

save_chart("13_cohort_retention_heatmap.png")

# ==========================================
# 15. RETENTION CURVE
# ==========================================

plt.figure(figsize=(12, 6))

plt.plot(
    retention_curve["cohort_index"],
    retention_curve["retention_rate"],
    marker="o",
    linewidth=2.5,
    color="#2A9D8F"
)

plt.fill_between(
    retention_curve["cohort_index"],
    retention_curve["retention_rate"],
    alpha=0.12,
    color="#2A9D8F"
)

plt.gca().yaxis.set_major_formatter(
    PercentFormatter(xmax=1)
)

plt.ylim(0, 1.05)

plt.xticks(retention_curve["cohort_index"])

plt.title("Weighted Customer Retention by Month")
plt.xlabel("Months Since First Purchase")
plt.ylabel("Retention Rate")

save_chart("14_retention_curve.png")

# ==========================================
# 16. CUSTOMER ACQUISITION
# ==========================================

plt.figure(figsize=(13, 6))

plt.bar(
    cohort_summary["cohort_month"],
    cohort_summary["new_customers"],
    color="#457B9D"
)

plt.title("First Observed Customers by Month")
plt.xlabel("Month")
plt.ylabel("Number of Customers")
plt.xticks(rotation=45)

save_chart("15_customer_acquisition.png")

# ==========================================
# 17. COHORT REVENUE HEATMAP
# ==========================================

cohort_revenue = retention_long.pivot(
    index="cohort_month",
    columns="cohort_index",
    values="revenue"
)

# Express revenue in thousands of GBP

plt.figure(figsize=(15, 9))

sns.heatmap(
    cohort_revenue / 1000,
    annot=True,
    fmt=".1f",
    cmap="Greens",
    linewidths=0.5,
    cbar_kws={"label": "Gross Revenue (GBP thousands)"}
)

plt.title("Gross Revenue by Customer Cohort")
plt.xlabel("Months Since First Purchase")
plt.ylabel("Cohort Month")

save_chart("16_cohort_revenue_heatmap.png")

# ==========================================
# 18. BUSINESS INSIGHTS
# ==========================================

print("\n" + "=" * 60)
print("COHORT & RETENTION ANALYSIS")
print("=" * 60)

print("\nObservation period:")

print("Start:", sales["invoice_date"].min())
print("End:", sales["invoice_date"].max())

print(f"\nTotal customers: {len(sales['customer_id'].unique()):,}")
print(f"Number of cohorts: {len(cohort_counts)}")

print("\nCOHORT SIZES:")

print(cohort_summary.to_string(index=False))

print("\nRETENTION MATRIX (%):")

print((retention * 100).round(1).to_string())

print("\nWEIGHTED RETENTION CURVE:")

curve_display = retention_curve.copy()

curve_display["retention_rate"] = (
        curve_display["retention_rate"] * 100
).round(2)

print(curve_display.to_string(index=False))

print("\nKEY RETENTION METRICS:")

for month in [1, 3, 6, 9]:

    result = retention_curve[
        retention_curve["cohort_index"] == month
        ]

    if not result.empty:

        rate = result.iloc[0]["retention_rate"]

        print(
            f"Month {month} retention: "
            f"{rate:.2%}"
        )

# Best cohort by first-month retention

if 1 in retention.columns:

    month_one = retention[1].dropna()

    if not month_one.empty:

        best_cohort = month_one.idxmax()

        print(
            "\nBest cohort by month-one retention:",
            best_cohort
        )

        print(
            f"Retention: "
            f"{month_one.loc[best_cohort]:.2%}"
        )

print("\nCohort analysis completed successfully!")
