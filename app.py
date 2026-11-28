
from pathlib import Path
import json

import pandas as pd
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go

# ============================================================
# PAGE CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="E-commerce Analytics",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "app_data"

PRIMARY = "#2DD4BF"
BLUE = "#60A5FA"
RED = "#F87171"
BACKGROUND = "#0E1625"
CARD = "#1B293D"

# ============================================================
# CUSTOM STYLING
# ============================================================

st.markdown("""
<style>
    .block-container {
        padding-top: 2rem;
        padding-bottom: 2rem;
    }

    [data-testid="stMetric"] {
        background-color: #1B293D;
        border: 1px solid #334155;
        padding: 18px;
        border-radius: 12px;
    }

    [data-testid="stMetricValue"] {
        color: #2DD4BF;
    }

    h1, h2, h3 {
        color: #F1F5F9;
    }

    .section-description {
        color: #94A3B8;
        font-size: 15px;
        margin-bottom: 20px;
    }
</style>
""", unsafe_allow_html=True)

# ============================================================
# LOAD DATA
# ============================================================

@st.cache_data
def load_data():

    with open(
            DATA_DIR / "business_metrics.json",
            encoding="utf-8"
    ) as file:
        metrics = json.load(file)

    datasets = {
        "monthly": "monthly_performance.csv",
        "countries": "country_performance.csv",
        "products": "product_performance.csv",
        "activity": "shopping_activity.csv",
        "distribution": "order_value_distribution.csv",
        "rfm": "rfm_summary.csv",
        "cohort": "cohort_retention_long.csv",
        "cohort_summary": "cohort_summary.csv",
        "retention": "retention_curve.csv"
    }

    data = {
        name: pd.read_csv(DATA_DIR / filename)
        for name, filename in datasets.items()
    }

    return metrics, data


metrics, data = load_data()

monthly = data["monthly"]
countries = data["countries"]
products = data["products"]
activity = data["activity"]
distribution = data["distribution"]
rfm = data["rfm"]
cohort = data["cohort"]
cohort_summary = data["cohort_summary"]
retention = data["retention"]

# ============================================================
# HELPER FUNCTIONS
# ============================================================

def money(value):
    return f"£{value:,.2f}"


def compact_money(value):

    if abs(value) >= 1_000_000:
        return f"£{value / 1_000_000:.2f}M"

    if abs(value) >= 1_000:
        return f"£{value / 1_000:.2f}K"

    return money(value)


def percentage(value):
    return f"{value:.2%}"


def style_chart(fig, height=400):

    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor=BACKGROUND,
        plot_bgcolor=BACKGROUND,
        font=dict(color="#E2E8F0", size=12),
        margin=dict(l=20, r=20, t=55, b=30),
        height=height,
        hoverlabel=dict(
            bgcolor=CARD,
            font_color="#FFFFFF"
        ),
        legend=dict(
            orientation="h",
            y=1.08
        )
    )

    fig.update_xaxes(
        gridcolor="#263449",
        zeroline=False
    )

    fig.update_yaxes(
        gridcolor="#263449",
        zeroline=False
    )

    return fig


def show_chart(fig, height=400):

    st.plotly_chart(
        style_chart(fig, height),
        use_container_width=True,
        config={"displaylogo": False}
    )


def retention_value(month):

    rows = retention[
        retention["cohort_index"] == month
        ]

    if rows.empty:
        return 0

    return float(rows["retention_rate"].iloc[0])


# ============================================================
# SIDEBAR
# ============================================================

st.sidebar.title("E-commerce Analytics")

st.sidebar.caption(
    "Business Intelligence Dashboard"
)

st.sidebar.markdown("---")

page = st.sidebar.radio(
    "Navigation",
    [
        "Executive Overview",
        "Sales & Products",
        "Customer Segmentation",
        "Customer Retention",
        "Data Explorer"
    ]
)

st.sidebar.markdown("---")

st.sidebar.subheader("Dataset Information")

st.sidebar.write("Source: UCI Online Retail")
st.sidebar.write("Period: 2010–2011")
st.sidebar.write("Raw records: 541,909")
st.sidebar.write("Countries: 38")

st.sidebar.markdown("---")

st.sidebar.markdown(
    "[GitHub Repository]"
    "(https://github.com/a1diyarchik/"
    "ecommerce-sales-customer-analytics)"
)

st.sidebar.caption(
    "Python • SQL • Power BI • Streamlit"
)

# ============================================================
# PAGE 1 — EXECUTIVE OVERVIEW
# ============================================================

if page == "Executive Overview":

    st.title("E-commerce Sales & Customer Analytics")

    st.caption(
        "Executive Overview | December 2010 – December 2011"
    )

    st.info(
        "KPIs represent the full observation period. "
        "Chart filters apply to individual visualizations."
    )

    row1 = st.columns(3)

    row1[0].metric(
        "Gross Revenue",
        compact_money(metrics["gross_revenue"])
    )

    row1[1].metric(
        "Estimated Net Revenue",
        compact_money(metrics["net_revenue"])
    )

    row1[2].metric(
        "Total Orders",
        f"{metrics['total_orders']:,}"
    )

    row2 = st.columns(3)

    row2[0].metric(
        "Identified Customers",
        f"{metrics['total_customers']:,}"
    )

    row2[1].metric(
        "Average Order Value",
        money(metrics["average_order_value"])
    )

    row2[2].metric(
        "Repeat Purchase Rate",
        percentage(metrics["repeat_purchase_rate"])
    )

    st.markdown("---")

    st.subheader("Monthly Revenue Performance")

    revenue_type = st.radio(
        "Revenue metric",
        ["Gross Revenue", "Estimated Net Revenue"],
        horizontal=True
    )

    revenue_column = (
        "revenue"
        if revenue_type == "Gross Revenue"
        else "net_revenue"
    )

    fig = px.area(
        monthly,
        x="year_month",
        y=revenue_column,
        markers=True,
        labels={
            "year_month": "Month",
            revenue_column: revenue_type
        },
        color_discrete_sequence=[PRIMARY]
    )

    fig.update_traces(
        line=dict(width=3)
    )

    fig.update_yaxes(tickprefix="£")

    show_chart(fig)

    st.caption(
        "December 2011 contains partial-month data."
    )

    left, right = st.columns(2)

    with left:

        st.subheader("Revenue by Country")

        top_n = st.slider(
            "Number of countries",
            min_value=5,
            max_value=20,
            value=10
        )

        top_countries = countries.nlargest(
            top_n, "revenue"
        ).sort_values("revenue")

        fig = px.bar(
            top_countries,
            x="revenue",
            y="country",
            orientation="h",
            labels={
                "revenue": "Gross Revenue",
                "country": ""
            },
            color_discrete_sequence=[BLUE]
        )

        fig.update_xaxes(tickprefix="£")

        show_chart(fig, 450)

    with right:

        st.subheader("Customer Loyalty")

        repeat = metrics["repeat_customers"]

        single = (
                metrics["total_customers"] - repeat
        )

        fig = go.Figure(
            go.Pie(
                labels=[
                    "Repeat Customers",
                    "Single-order Customers"
                ],
                values=[repeat, single],
                hole=0.65,
                marker=dict(
                    colors=[PRIMARY, "#475569"]
                ),
                textinfo="percent"
            )
        )

        fig.add_annotation(
            text=percentage(
                metrics["repeat_purchase_rate"]
            ),
            x=0.5,
            y=0.5,
            showarrow=False,
            font=dict(size=26)
        )

        show_chart(fig, 450)

    st.subheader("Key Business Insights")

    col1, col2, col3 = st.columns(3)

    col1.success(
        "**Revenue Concentration**\n\n"
        "The United Kingdom generates "
        "approximately 84.59% of gross revenue."
    )

    col2.info(
        "**Peak Sales Month**\n\n"
        "November 2011 generated approximately "
        "£1.50 million in gross revenue."
    )

    col3.warning(
        "**Returns and Adjustments**\n\n"
        "Return value represents approximately "
        "8.40% of gross revenue."
    )

# ============================================================
# PAGE 2 — SALES AND PRODUCTS
# ============================================================

elif page == "Sales & Products":

    st.title("Sales & Product Performance")

    st.caption(
        "Product analytics, order trends and returns"
    )

    a, b, c = st.columns(3)

    a.metric(
        "Total Units Sold",
        f"{metrics['total_units']:,}"
    )

    b.metric(
        "Return Value",
        compact_money(metrics["return_value"])
    )

    c.metric(
        "Return Value Rate",
        percentage(metrics["return_value_rate"])
    )

    st.markdown("---")

    left, right = st.columns(2)

    with left:

        st.subheader("Monthly Sales Orders")

        fig = px.bar(
            monthly,
            x="year_month",
            y="orders",
            labels={
                "year_month": "Month",
                "orders": "Orders"
            },
            color_discrete_sequence=[BLUE]
        )

        show_chart(fig)

    with right:

        st.subheader("Monthly Return Value")

        fig = px.bar(
            monthly,
            x="year_month",
            y="return_value",
            labels={
                "year_month": "Month",
                "return_value": "Return Value"
            },
            color_discrete_sequence=[RED]
        )

        fig.update_yaxes(tickprefix="£")

        show_chart(fig)

    st.subheader("Product Performance Ranking")

    a, b = st.columns(2)

    with a:

        product_metric = st.selectbox(
            "Rank products by",
            [
                "Gross Revenue",
                "Units Sold",
                "Number of Orders"
            ]
        )

    with b:

        product_count = st.slider(
            "Number of products",
            min_value=5,
            max_value=30,
            value=10
        )

    metric_map = {
        "Gross Revenue": "revenue",
        "Units Sold": "units",
        "Number of Orders": "orders"
    }

    selected_metric = metric_map[product_metric]

    top_products = products.nlargest(
        product_count,
        selected_metric
    ).sort_values(selected_metric)

    fig = px.bar(
        top_products,
        x=selected_metric,
        y="product_label",
        orientation="h",
        color=selected_metric,
        color_continuous_scale=[
            "#164E63", PRIMARY
        ],
        labels={
            "product_label": "",
            selected_metric: product_metric
        },
        hover_data=[
            "stock_code",
            "revenue",
            "units",
            "orders"
        ]
    )

    fig.update_layout(coloraxis_showscale=False)

    if selected_metric == "revenue":
        fig.update_xaxes(tickprefix="£")

    show_chart(
        fig,
        max(450, product_count * 28)
    )

    st.caption(
        "Product rankings exclude administrative "
        "and service codes using a merchandise heuristic."
    )

    st.markdown("---")

    st.subheader("Shopping Activity")

    days = [
        "Monday",
        "Tuesday",
        "Wednesday",
        "Thursday",
        "Friday",
        "Saturday",
        "Sunday"
    ]

    activity_matrix = activity.pivot(
        index="day_of_week",
        columns="hour",
        values="orders"
    ).reindex(days).fillna(0)

    fig = px.imshow(
        activity_matrix,
        aspect="auto",
        color_continuous_scale=[
            "#1B293D", "#0F766E", PRIMARY
        ],
        labels=dict(
            x="Hour",
            y="Day of Week",
            color="Orders"
        )
    )

    show_chart(fig)

    st.subheader("Order Value Distribution")

    fig = px.bar(
        distribution,
        x="order_value_range",
        y="orders",
        labels={
            "order_value_range": "Order Value (GBP)",
            "orders": "Number of Orders"
        },
        color_discrete_sequence=[BLUE]
    )

    show_chart(fig)

# ============================================================
# PAGE 3 — CUSTOMER SEGMENTATION
# ============================================================

elif page == "Customer Segmentation":

    st.title("Customer Segmentation")

    st.caption(
        "RFM Analysis | Historical Customer Behavior"
    )

    champions = rfm.loc[
        rfm["segment"] == "Champions",
        "customers"
    ].sum()

    loyal = rfm.loc[
        rfm["segment"] == "Loyal Customers",
        "customers"
    ].sum()

    at_risk = rfm.loc[
        rfm["segment"].isin(
            ["At Risk", "Can't Lose Them"]
        ),
        "customers"
    ].sum()

    a, b, c, d = st.columns(4)

    a.metric(
        "Total RFM Customers",
        f"{int(rfm['customers'].sum()):,}"
    )

    b.metric(
        "Champions",
        f"{int(champions):,}"
    )

    c.metric(
        "Loyal Customers",
        f"{int(loyal):,}"
    )

    d.metric(
        "Customers at Risk",
        f"{int(at_risk):,}"
    )

    st.markdown("---")

    segments = st.multiselect(
        "Select customer segments",
        options=rfm["segment"].tolist(),
        default=rfm["segment"].tolist()
    )

    selected_rfm = rfm[
        rfm["segment"].isin(segments)
    ]

    if selected_rfm.empty:
        st.warning("Select at least one segment.")
        st.stop()

    left, right = st.columns(2)

    with left:

        st.subheader("Customers by Segment")

        fig = px.bar(
            selected_rfm.sort_values("customers"),
            x="customers",
            y="segment",
            orientation="h",
            color_discrete_sequence=[BLUE],
            labels={
                "customers": "Customers",
                "segment": ""
            }
        )

        show_chart(fig, 450)

    with right:

        st.subheader("Gross Revenue by Segment")

        fig = px.bar(
            selected_rfm.sort_values(
                "total_revenue"
            ),
            x="total_revenue",
            y="segment",
            orientation="h",
            color_discrete_sequence=[PRIMARY],
            labels={
                "total_revenue": "Gross Revenue",
                "segment": ""
            }
        )

        fig.update_xaxes(tickprefix="£")

        show_chart(fig, 450)

    st.subheader("RFM Behavioral Analysis")

    fig = px.scatter(
        selected_rfm,
        x="avg_recency",
        y="avg_frequency",
        size="customers",
        color="segment",
        hover_name="segment",
        hover_data=[
            "avg_monetary",
            "total_revenue"
        ],
        size_max=60,
        labels={
            "avg_recency": "Average Recency (Days)",
            "avg_frequency": "Average Frequency",
            "segment": "Segment"
        }
    )

    show_chart(fig, 500)

    strategies = {
        "Champions":
            "VIP rewards and exclusive product access",
        "Loyal Customers":
            "Loyalty programs and cross-selling",
        "At Risk":
            "Personalized win-back campaigns",
        "Can't Lose Them":
            "Priority retention and exclusive offers",
        "Potential Loyalists":
            "Personalized product recommendations",
        "Need Attention":
            "Targeted promotions and reminders",
        "Hibernating":
            "Low-cost reactivation campaigns",
        "Lost":
            "Limited reactivation campaigns",
        "Promising":
            "Second-purchase incentives",
        "New Customers":
            "Welcome campaigns and onboarding offers"
    }

    rfm_table = selected_rfm.copy()

    rfm_table["marketing_strategy"] = (
        rfm_table["segment"].map(strategies)
    )

    st.subheader(
        "Customer Segment Performance"
    )

    st.dataframe(
        rfm_table.sort_values(
            "total_revenue",
            ascending=False
        ),
        use_container_width=True,
        hide_index=True,
        column_config={
            "segment": "Segment",
            "customers": "Customers",
            "avg_recency": st.column_config.NumberColumn(
                "Avg. Recency",
                format="%.2f"
            ),
            "avg_frequency": st.column_config.NumberColumn(
                "Avg. Frequency",
                format="%.2f"
            ),
            "avg_monetary": st.column_config.NumberColumn(
                "Avg. Monetary",
                format="£%.2f"
            ),
            "total_revenue": st.column_config.NumberColumn(
                "Gross Revenue",
                format="£%.2f"
            ),
            "customer_share_pct":
                st.column_config.NumberColumn(
                    "Customer Share (%)",
                    format="%.2f"
                ),
            "revenue_share_pct":
                st.column_config.NumberColumn(
                    "Revenue Share (%)",
                    format="%.2f"
                ),
            "marketing_strategy": "Marketing Strategy"
        }
    )

    st.success(
        "Champions account for approximately 21% of "
        "customers but generate 63.87% of identified "
        "customer gross revenue."
    )

    st.caption(
        "RFM reference date: December 10, 2011. "
        "Segments describe historical purchasing behavior "
        "and are not predictive churn classifications."
    )

# ============================================================
# PAGE 4 — CUSTOMER RETENTION
# ============================================================

elif page == "Customer Retention":

    st.title("Customer Retention")

    st.caption(
        "Cohort Analysis | December 2010 – November 2011"
    )

    cohort_sizes = (
        cohort.loc[
            cohort["cohort_index"] == 0,
            ["cohort_month", "cohort_size"]
        ]
        .drop_duplicates("cohort_month")
        .sort_values("cohort_month")
    )

    a, b, c, d = st.columns(4)

    a.metric(
        "Cohort Customers",
        f"{int(cohort_sizes['cohort_size'].sum()):,}"
    )

    b.metric(
        "Monthly Cohorts",
        str(cohort["cohort_month"].nunique())
    )

    c.metric(
        "Month 1 Retention",
        f"{retention_value(1):.2f}%"
    )

    d.metric(
        "Month 3 Retention",
        f"{retention_value(3):.2f}%"
    )

    st.markdown("---")

    st.subheader("Customer Cohort Retention Heatmap")

    heatmap_data = cohort.copy()

    # Calculate percentages directly from cohort counts
    heatmap_data["retention_pct"] = (
            heatmap_data["active_customers"]
            / heatmap_data["cohort_size"]
            * 100
    )

    retention_matrix = heatmap_data.pivot(
        index="cohort_month",
        columns="cohort_index",
        values="retention_pct"
    )

    fig = px.imshow(
        retention_matrix,
        text_auto=".1f",
        aspect="auto",
        zmin=0,
        zmax=100,
        color_continuous_scale=[
            "#1B293D",
            "#0F766E",
            PRIMARY
        ],
        labels=dict(
            x="Months Since First Purchase",
            y="Cohort Month",
            color="Retention (%)"
        )
    )

    fig.update_xaxes(
        dtick=1,
        side="top"
    )

    show_chart(fig, 520)

    st.caption(
        "Blank cells represent unobserved future "
        "cohort periods, not zero retention."
    )

    left, right = st.columns(2)

    with left:

        st.subheader("Weighted Customer Retention")

        fig = px.line(
            retention,
            x="cohort_index",
            y="retention_rate",
            markers=True,
            hover_data=[
                "eligible_customers",
                "active_customers",
                "observed_cohorts"
            ],
            color_discrete_sequence=[PRIMARY],
            labels={
                "cohort_index": "Months Since First Purchase",
                "retention_rate": "Retention Rate"
            }
        )

        fig.update_yaxes(
            range=[0, 105],
            ticksuffix="%"
        )

        fig.update_xaxes(dtick=1)

        show_chart(fig, 400)

    with right:

        st.subheader("Monthly Customer Acquisition")

        fig = px.bar(
            cohort_sizes,
            x="cohort_month",
            y="cohort_size",
            text="cohort_size",
            color_discrete_sequence=[BLUE],
            labels={
                "cohort_month": "Cohort Month",
                "cohort_size": "Customers"
            }
        )

        fig.update_traces(
            textposition="outside"
        )

        show_chart(fig, 400)

    st.warning(
        "Later retention horizons contain fewer "
        "eligible cohorts. The Month 11 retention rate "
        "represents only the December 2010 cohort."
    )

    st.caption(
        "Only complete calendar months are included. "
        "Customer acquisition is based on first observed "
        "purchases rather than verified lifetime acquisition."
    )

# ============================================================
# PAGE 5 — DATA EXPLORER
# ============================================================

elif page == "Data Explorer":

    st.title("Data Explorer")

    st.caption(
        "Explore and download aggregated analytical datasets"
    )

    datasets = {
        "Monthly Performance": monthly,
        "Country Performance": countries,
        "Product Performance": products,
        "Shopping Activity": activity,
        "Order Value Distribution": distribution,
        "RFM Customer Segments": rfm,
        "Cohort Retention": cohort,
        "Cohort Summary": cohort_summary,
        "Weighted Retention": retention
    }

    selected_dataset = st.selectbox(
        "Select dataset",
        list(datasets.keys())
    )

    df = datasets[selected_dataset].copy()

    search = st.text_input(
        "Search dataset",
        placeholder="Enter a keyword..."
    )

    if search:

        mask = df.astype(str).apply(
            lambda column: column.str.contains(
                search,
                case=False,
                regex=False,
                na=False
            )
        ).any(axis=1)

        df = df[mask]

    a, b = st.columns(2)

    a.metric("Records", f"{len(df):,}")
    b.metric("Columns", len(df.columns))

    st.dataframe(
        df,
        use_container_width=True,
        hide_index=True
    )

    st.download_button(
        label="Download CSV",
        data=df.to_csv(index=False).encode("utf-8"),
        file_name=(
                selected_dataset.lower()
                .replace(" ", "_") + ".csv"
        ),
        mime="text/csv"
    )

    st.caption(
        "The explorer contains aggregated datasets only. "
        "Individual customer identifiers and raw transactions "
        "are not included."
    )

# ============================================================
# FOOTER
# ============================================================

st.markdown("---")

st.markdown(
    """
    <div style="
        text-align:center;
        color:#94A3B8;
        font-size:13px;
        padding:12px;
    ">
        E-commerce Sales & Customer Analytics<br>
        Developed by Aldiyar Nassyrov<br>
        Python | SQL | Power BI | Streamlit<br>
        Data Source: UCI Online Retail Dataset
    </div>
    """,
    unsafe_allow_html=True
)
