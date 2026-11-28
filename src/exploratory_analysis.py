
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from matplotlib.ticker import StrMethodFormatter
from pathlib import Path

# ==========================================
# 1. PROJECT PATHS
# ==========================================

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data" / "processed"
OUTPUT_DIR = BASE_DIR / "visualizations"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# ==========================================
# 2. LOAD DATA
# ==========================================

sales = pd.read_csv(
    DATA_DIR / "clean_sales.csv",
    dtype={"invoice_no": str, "stock_code": str},
    parse_dates=["invoice_date"]
)

returns = pd.read_csv(
    DATA_DIR / "returns.csv",
    dtype={"invoice_no": str, "stock_code": str},
    parse_dates=["invoice_date"]
)

customers = pd.read_csv(
    DATA_DIR / "customer_sales.csv",
    dtype={"invoice_no": str, "stock_code": str}
)

# ==========================================
# 3. VISUALIZATION SETTINGS
# ==========================================

sns.set_theme(style="whitegrid")

plt.rcParams["figure.dpi"] = 150
plt.rcParams["axes.titlesize"] = 15
plt.rcParams["axes.labelsize"] = 11

BLUE = "#457B9D"
GREEN = "#2A9D8F"
ORANGE = "#E76F51"
PURPLE = "#8073AC"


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
# 4. MONTHLY REVENUE
# ==========================================

monthly = sales.groupby("year_month").agg(
    revenue=("revenue", "sum"),
    orders=("invoice_no", "nunique"),
    units=("quantity", "sum")
).reset_index()

monthly["average_order_value"] = (
        monthly["revenue"] / monthly["orders"]
)

plt.figure(figsize=(13, 6))

plt.plot(
    monthly["year_month"],
    monthly["revenue"],
    marker="o",
    linewidth=2.5,
    color=BLUE
)

plt.fill_between(
    monthly["year_month"],
    monthly["revenue"],
    alpha=0.12,
    color=BLUE
)

plt.title("Monthly Gross Sales Revenue")
plt.xlabel("Month")
plt.ylabel("Revenue (GBP)")
plt.xticks(rotation=45)

plt.gca().yaxis.set_major_formatter(
    StrMethodFormatter("£{x:,.0f}")
)

plt.figtext(
    0.5, 0.01,
    "December 2011 contains partial-month data.",
    ha="center",
    fontsize=9
)

plt.subplots_adjust(bottom=0.18)

save_chart("01_monthly_revenue.png")


# ==========================================
# 5. MONTHLY ORDERS
# ==========================================

plt.figure(figsize=(13, 6))

plt.bar(
    monthly["year_month"],
    monthly["orders"],
    color=BLUE
)

plt.title("Monthly Sales Orders")
plt.xlabel("Month")
plt.ylabel("Unique Sales Orders")
plt.xticks(rotation=45)

plt.gca().yaxis.set_major_formatter(
    StrMethodFormatter("{x:,.0f}")
)

plt.figtext(
    0.5, 0.01,
    "December 2011 contains partial-month data.",
    ha="center",
    fontsize=9
)

save_chart("02_monthly_orders.png")


# ==========================================
# 6. PRODUCT PERFORMANCE
# ==========================================

# Use numeric merchandise codes with optional
# letter suffixes to exclude common service codes.

product_sales = sales[
    sales["stock_code"].str.fullmatch(
        r"\d{5}[A-Za-z]*", na=False
    )
].copy()

# Select a consistent display name per product.

product_names = (
    product_sales.groupby("stock_code")["description"]
    .agg(lambda x: x.value_counts().index[0])
    .rename("product_name")
)

products = product_sales.groupby("stock_code").agg(
    revenue=("revenue", "sum"),
    quantity=("quantity", "sum")
).join(product_names).reset_index()

products["label"] = (
        products["product_name"].str.slice(0, 38)
        + " [" + products["stock_code"] + "]"
)

# Top products by revenue
top_revenue = products.nlargest(
    10, "revenue"
).sort_values("revenue")

plt.figure(figsize=(12, 7))

plt.barh(
    top_revenue["label"],
    top_revenue["revenue"],
    color=GREEN
)

plt.title("Top 10 Products by Gross Revenue")
plt.xlabel("Revenue (GBP)")
plt.ylabel("Product")

plt.gca().xaxis.set_major_formatter(
    StrMethodFormatter("£{x:,.0f}")
)

save_chart("03_top_products_revenue.png")

# Top products by quantity
top_quantity = products.nlargest(
    10, "quantity"
).sort_values("quantity")

plt.figure(figsize=(12, 7))

plt.barh(
    top_quantity["label"],
    top_quantity["quantity"],
    color=PURPLE
)

plt.title("Top 10 Products by Units Sold")
plt.xlabel("Units Sold")
plt.ylabel("Product")

plt.gca().xaxis.set_major_formatter(
    StrMethodFormatter("{x:,.0f}")
)

save_chart("04_top_products_quantity.png")


# ==========================================
# 7. GEOGRAPHICAL ANALYSIS
# ==========================================

country_sales = sales.groupby("country").agg(
    revenue=("revenue", "sum"),
    orders=("invoice_no", "nunique")
).reset_index()

# Exclude the UK from this chart to improve
# visibility of international markets.

international = country_sales[
    country_sales["country"] != "United Kingdom"
    ]

top_countries = international.nlargest(
    10, "revenue"
).sort_values("revenue")

plt.figure(figsize=(12, 7))

plt.barh(
    top_countries["country"],
    top_countries["revenue"],
    color=BLUE
)

plt.title("Top 10 International Markets by Revenue")
plt.xlabel("Revenue (GBP)")
plt.ylabel("Country")

plt.gca().xaxis.set_major_formatter(
    StrMethodFormatter("£{x:,.0f}")
)

save_chart("05_revenue_by_country.png")


# ==========================================
# 8. SHOPPING ACTIVITY HEATMAP
# ==========================================

days = [
    "Monday", "Tuesday", "Wednesday",
    "Thursday", "Friday", "Saturday", "Sunday"
]

# Count unique orders rather than product rows.

activity = sales.groupby(
    ["day_of_week", "hour"]
)["invoice_no"].nunique().unstack(fill_value=0)

activity = activity.reindex(
    days, fill_value=0
)

plt.figure(figsize=(14, 6))

sns.heatmap(
    activity,
    cmap="YlGnBu",
    annot=True,
    fmt="g",
    linewidths=0.5,
    cbar_kws={"label": "Unique Orders"}
)

plt.title("Shopping Activity by Day and Hour")
plt.xlabel("Hour of Day")
plt.ylabel("Day of Week")

save_chart("06_shopping_activity.png")


# ==========================================
# 9. ORDER VALUE DISTRIBUTION
# ==========================================

order_values = sales.groupby(
    "invoice_no"
)["revenue"].sum()

# Display the central 99% for readability.
# All orders remain included in business KPIs.

upper_limit = order_values.quantile(0.99)

display_orders = order_values[
    order_values <= upper_limit
    ]

plt.figure(figsize=(12, 6))

sns.histplot(
    display_orders,
    bins=50,
    color=BLUE
)

plt.axvline(
    order_values.median(),
    color=ORANGE,
    linestyle="--",
    label=f"Median: £{order_values.median():,.2f}"
)

plt.title("Order Value Distribution (Up to 99th Percentile)")
plt.xlabel("Order Value (GBP)")
plt.ylabel("Number of Orders")
plt.legend()

save_chart("07_order_value_distribution.png")


# ==========================================
# 10. MONTHLY RETURNS
# ==========================================

monthly_returns = returns.groupby(
    "year_month"
)["return_amount"].sum()

monthly_returns = monthly_returns.reindex(
    monthly["year_month"],
    fill_value=0
)

plt.figure(figsize=(13, 6))

plt.bar(
    monthly_returns.index,
    monthly_returns.values,
    color=ORANGE
)

plt.title("Monthly Returns and Negative Adjustments")
plt.xlabel("Month")
plt.ylabel("Return Value (GBP)")
plt.xticks(rotation=45)

plt.gca().yaxis.set_major_formatter(
    StrMethodFormatter("£{x:,.0f}")
)

plt.figtext(
    0.5, 0.01,
    "December 2011 contains partial-month data.",
    ha="center",
    fontsize=9
)

save_chart("08_monthly_returns.png")


# ==========================================
# 11. BUSINESS INSIGHTS
# ==========================================

gross_revenue = sales["revenue"].sum()
return_value = returns["return_amount"].sum()

uk_revenue = sales.loc[
    sales["country"] == "United Kingdom",
    "revenue"
].sum()

customer_orders = customers.groupby(
    "customer_id"
)["invoice_no"].nunique()

repeat_customers = (
        customer_orders > 1
).sum()

repeat_purchase_rate = (
        repeat_customers / len(customer_orders) * 100
)

# Exclude incomplete December 2011
# when comparing complete calendar months.

complete_months = monthly[
    monthly["year_month"] != "2011-12"
    ]

best_month = complete_months.loc[
    complete_months["revenue"].idxmax()
]

print("\n" + "=" * 60)
print("E-COMMERCE EXPLORATORY DATA ANALYSIS")
print("=" * 60)

print(f"\nGross revenue: GBP {gross_revenue:,.2f}")

print(
    f"Estimated net sales: "
    f"GBP {gross_revenue - return_value:,.2f}"
)

print(
    f"Return value as percentage of gross sales: "
    f"{return_value / gross_revenue * 100:.2f}%"
)

print(
    f"UK revenue share: "
    f"{uk_revenue / gross_revenue * 100:.2f}%"
)

print(f"\nBest complete month: {best_month['year_month']}")

print(
    f"Best month revenue: "
    f"GBP {best_month['revenue']:,.2f}"
)

print(
    f"\nMedian order value: "
    f"GBP {order_values.median():,.2f}"
)

print(
    f"Average order value: "
    f"GBP {order_values.mean():,.2f}"
)

print(f"\nIdentified customers: {len(customer_orders):,}")
print(f"Repeat customers: {repeat_customers:,}")

print(
    f"Repeat purchase rate: "
    f"{repeat_purchase_rate:.2f}%"
)

print("\nTOP 5 PRODUCTS BY REVENUE:")

print(products.nlargest(5, "revenue")[
          ["stock_code", "product_name", "revenue"]
      ].to_string(index=False))

print("\nTOP 5 COUNTRIES BY REVENUE:")

print(country_sales.nlargest(5, "revenue")
      .to_string(index=False))

print("\nMONTHLY BUSINESS PERFORMANCE:")

print(monthly.round(2).to_string(index=False))

print("\nEDA completed successfully!")
print("Visualizations saved to:", OUTPUT_DIR)
