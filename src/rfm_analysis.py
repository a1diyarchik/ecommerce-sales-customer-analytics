
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np

from pathlib import Path
from matplotlib.ticker import StrMethodFormatter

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

# Reference date: one day after the last
# observed purchase date

reference_date = (
        sales["invoice_date"].max().normalize()
        + pd.Timedelta(days=1)
)

print("RFM reference date:", reference_date.date())

# ==========================================
# 3. CALCULATE RFM METRICS
# ==========================================

rfm = sales.groupby("customer_id").agg(
    recency=(
        "invoice_date",
        lambda x: (
                reference_date - x.max().normalize()
        ).days
    ),
    frequency=("invoice_no", "nunique"),
    monetary=("revenue", "sum")
).reset_index()

# ==========================================
# 4. ASSIGN RFM SCORES
# ==========================================

# Percentile-based scoring.
# Customers with identical values receive
# identical scores for the same metric.

def calculate_score(series, reverse=False):

    percentiles = series.rank(
        method="average",
        pct=True
    )

    scores = np.ceil(
        percentiles * 5
    ).clip(1, 5).astype(int)

    if reverse:
        scores = 6 - scores

    return scores


# Lower recency is better
rfm["r_score"] = calculate_score(
    rfm["recency"], reverse=True
)

# Higher frequency and monetary are better
rfm["f_score"] = calculate_score(
    rfm["frequency"]
)

rfm["m_score"] = calculate_score(
    rfm["monetary"]
)

rfm["rfm_score"] = (
        rfm["r_score"].astype(str)
        + rfm["f_score"].astype(str)
        + rfm["m_score"].astype(str)
)

rfm["rfm_total_score"] = (
        rfm["r_score"]
        + rfm["f_score"]
        + rfm["m_score"]
)

# ==========================================
# 5. CUSTOMER SEGMENTATION
# ==========================================

def assign_segment(row):

    r = row["r_score"]
    f = row["f_score"]
    m = row["m_score"]

    if r >= 4 and f >= 4 and m >= 4:
        return "Champions"

    elif r >= 3 and f >= 4:
        return "Loyal Customers"

    elif r >= 4 and f >= 3:
        return "Potential Loyalists"

    elif r == 5 and f <= 2:
        return "New Customers"

    elif r == 4 and f <= 2:
        return "Promising"

    elif r <= 2 and f >= 4 and m >= 4:
        return "Can't Lose Them"

    elif r <= 2 and (f >= 3 or m >= 4):
        return "At Risk"

    elif r == 1 and f <= 2 and m <= 2:
        return "Lost"

    elif r <= 2:
        return "Hibernating"

    else:
        return "Need Attention"


rfm["segment"] = rfm.apply(
    assign_segment,
    axis=1
)

# ==========================================
# 6. MARKETING RECOMMENDATIONS
# ==========================================

strategies = {
    "Champions":
        "VIP rewards and exclusive product access",

    "Loyal Customers":
        "Loyalty programs and cross-selling",

    "Potential Loyalists":
        "Personalized product recommendations",

    "New Customers":
        "Welcome campaigns and onboarding offers",

    "Promising":
        "Second-purchase incentives",

    "Need Attention":
        "Targeted promotions and reminders",

    "At Risk":
        "Personalized win-back campaigns",

    "Can't Lose Them":
        "Priority retention and exclusive offers",

    "Hibernating":
        "Low-cost reactivation campaigns",

    "Lost":
        "Limited reactivation campaigns"
}

rfm["recommended_strategy"] = (
    rfm["segment"].map(strategies)
)

# ==========================================
# 7. SEGMENT SUMMARY
# ==========================================

summary = rfm.groupby("segment").agg(
    customers=("customer_id", "count"),
    avg_recency=("recency", "mean"),
    avg_frequency=("frequency", "mean"),
    avg_monetary=("monetary", "mean"),
    total_revenue=("monetary", "sum")
).reset_index()

summary["customer_share_pct"] = (
        summary["customers"]
        / summary["customers"].sum() * 100
)

summary["revenue_share_pct"] = (
        summary["total_revenue"]
        / summary["total_revenue"].sum() * 100
)

summary["recommended_strategy"] = (
    summary["segment"].map(strategies)
)

summary = summary.sort_values(
    "total_revenue",
    ascending=False
).reset_index(drop=True)

# ==========================================
# 8. DATA VALIDATION
# ==========================================

assert rfm["customer_id"].is_unique
assert rfm["recency"].ge(1).all()
assert rfm["frequency"].ge(1).all()
assert rfm["monetary"].gt(0).all()

assert summary["customers"].sum() == len(rfm)

assert np.isclose(
    rfm["monetary"].sum(),
    sales["revenue"].sum()
)

# ==========================================
# 9. SAVE RESULTS
# ==========================================

rfm.to_csv(
    DATA_DIR / "rfm_customers.csv",
    index=False
)

summary.to_csv(
    DATA_DIR / "rfm_summary.csv",
    index=False
)

print("Saved: rfm_customers.csv")
print("Saved: rfm_summary.csv")

# ==========================================
# 10. VISUALIZATION SETTINGS
# ==========================================

sns.set_theme(style="whitegrid")

segment_colors = {
    "Champions": "#169A73",
    "Loyal Customers": "#4385C5",
    "Potential Loyalists": "#63A6A0",
    "New Customers": "#85A95B",
    "Promising": "#B3A250",
    "Need Attention": "#D3A34D",
    "At Risk": "#DB8052",
    "Can't Lose Them": "#C65A5A",
    "Hibernating": "#8997AC",
    "Lost": "#677384"
}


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
# 11. CUSTOMER DISTRIBUTION BY SEGMENT
# ==========================================

plot_data = summary.sort_values("customers")

plt.figure(figsize=(12, 7))

plt.barh(
    plot_data["segment"],
    plot_data["customers"],
    color=plot_data["segment"].map(segment_colors)
)

plt.title("Customer Distribution by RFM Segment")
plt.xlabel("Number of Customers")
plt.ylabel("Customer Segment")

save_chart("09_rfm_customer_distribution.png")

# ==========================================
# 12. REVENUE BY CUSTOMER SEGMENT
# ==========================================

plot_data = summary.sort_values("total_revenue")

plt.figure(figsize=(12, 7))

plt.barh(
    plot_data["segment"],
    plot_data["total_revenue"],
    color=plot_data["segment"].map(segment_colors)
)

plt.title("Gross Revenue by Customer Segment")
plt.xlabel("Revenue (GBP)")
plt.ylabel("Customer Segment")

plt.gca().xaxis.set_major_formatter(
    StrMethodFormatter("£{x:,.0f}")
)

save_chart("10_rfm_segment_revenue.png")

# ==========================================
# 13. RFM HEATMAP
# ==========================================

heatmap = pd.crosstab(
    rfm["r_score"],
    rfm["f_score"]
).reindex(
    index=range(5, 0, -1),
    columns=range(1, 6),
    fill_value=0
)

plt.figure(figsize=(9, 7))

sns.heatmap(
    heatmap,
    annot=True,
    fmt="d",
    cmap="YlGnBu",
    linewidths=1,
    cbar_kws={"label": "Customers"}
)

plt.title("Recency and Frequency Score Matrix")
plt.xlabel("Frequency Score")
plt.ylabel("Recency Score")

save_chart("11_rfm_heatmap.png")

# ==========================================
# 14. CUSTOMER SHARE VS REVENUE SHARE
# ==========================================

comparison = summary.set_index("segment")[[
    "customer_share_pct",
    "revenue_share_pct"
]]

comparison = comparison.rename(columns={
    "customer_share_pct": "Customer Share",
    "revenue_share_pct": "Revenue Share"
})

comparison.sort_values(
    "Revenue Share"
).plot(
    kind="barh",
    figsize=(12, 8),
    color=["#457B9D", "#2A9D8F"]
)

plt.title("Customer Share vs Revenue Contribution")
plt.xlabel("Percentage (%)")
plt.ylabel("Customer Segment")
plt.legend()

save_chart("12_rfm_share_comparison.png")

# ==========================================
# 15. DISPLAY BUSINESS INSIGHTS
# ==========================================

print("\n" + "=" * 60)
print("RFM CUSTOMER SEGMENTATION RESULTS")
print("=" * 60)

print(f"\nTotal customers: {len(rfm):,}")

print(f"Customer segments: {rfm['segment'].nunique()}")

print(
    f"Total customer revenue: "
    f"GBP {rfm['monetary'].sum():,.2f}"
)

print("\nRFM descriptive statistics:")

print(
    rfm[["recency", "frequency", "monetary"]]
    .describe()
    .round(2)
)

print("\nCUSTOMER SEGMENT SUMMARY:")

print(
    summary[[
        "segment",
        "customers",
        "avg_recency",
        "avg_frequency",
        "avg_monetary",
        "total_revenue",
        "customer_share_pct",
        "revenue_share_pct"
    ]].round(2).to_string(index=False)
)

# Highest revenue segment

best_segment = summary.iloc[0]

print("\nHIGHEST REVENUE SEGMENT:")

print("Segment:", best_segment["segment"])

print(
    f"Revenue: GBP "
    f"{best_segment['total_revenue']:,.2f}"
)

print(
    f"Revenue share: "
    f"{best_segment['revenue_share_pct']:.2f}%"
)

# Customers requiring retention attention

risk = rfm[
    rfm["segment"].isin([
        "At Risk",
        "Can't Lose Them"
    ])
]

print("\nRETENTION OPPORTUNITY:")

print(f"Customers at risk: {len(risk):,}")

print(
    f"Historical gross spending: "
    f"GBP {risk['monetary'].sum():,.2f}"
)

print("\nTOP 10 CUSTOMERS BY MONETARY VALUE:")

print(
    rfm.nlargest(10, "monetary")[[
        "customer_id",
        "recency",
        "frequency",
        "monetary",
        "rfm_score",
        "segment"
    ]].round(2).to_string(index=False)
)

print("\nRFM analysis completed successfully!")
