
# E-commerce Sales & Customer Analytics

[![Open in Streamlit](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://ecommerce-bi-analytics.streamlit.app/)

![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)
![SQL](https://img.shields.io/badge/SQL-4479A1?style=for-the-badge&logo=sqlite&logoColor=white)
![Power BI](https://img.shields.io/badge/Power_BI-F2C811?style=for-the-badge&logo=powerbi&logoColor=black)
![Pandas](https://img.shields.io/badge/Pandas-150458?style=for-the-badge&logo=pandas&logoColor=white)

## Project Overview

An end-to-end e-commerce analytics project focused on sales performance, customer purchasing behavior, customer segmentation, and retention analysis.

The project transforms more than 540,000 raw transaction records into actionable business insights using Python, SQL, and Microsoft Power BI.

The primary objective is to identify revenue drivers, understand customer behavior, evaluate retention patterns, and develop data-driven marketing recommendations.

## Business Objectives

- Analyze revenue and monthly sales performance.
- Identify the most valuable products and markets.
- Evaluate returns and negative transaction adjustments.
- Segment customers using RFM analysis.
- Identify high-value and potentially at-risk customers.
- Analyze customer retention using monthly cohorts.
- Build an interactive, multi-page Power BI dashboard.

## Dataset

The project uses the Online Retail dataset from the UCI Machine Learning Repository.

Dataset source:
https://archive.ics.uci.edu/dataset/352/online+retail

The dataset contains transactions from a UK-based online retailer between December 2010 and December 2011.

| Attribute | Value |
|---|---:|
| Original transaction records | 541,909 |
| Original features | 8 |
| Countries | 38 |
| Valid sales records | 524,878 |
| Identified customer sales records | 392,692 |
| Return records | 9,251 |
| Identified purchasing customers | 4,338 |
| Observation period | Dec 2010 - Dec 2011 |

## Technologies Used

| Technology | Purpose |
|---|---|
| Python | Data processing and analysis |
| Pandas | Data manipulation |
| NumPy | Numerical calculations |
| Matplotlib | Data visualization |
| Seaborn | Statistical visualization |
| SQLite | Relational database management |
| SQL | Business analytics and reporting |
| Power BI | Interactive business intelligence dashboards |
| DAX | Dynamic business metrics |
| Power Query | Data preparation and transformation |
| Git & GitHub | Version control and documentation |

## Data Cleaning and Preparation

The data preparation pipeline includes:

- Removing 5,268 duplicate records.
- Standardizing column names and data types.
- Handling missing customer identifiers.
- Separating sales from returns and adjustments.
- Excluding invalid transaction records.
- Standardizing country names.
- Creating revenue and date-related features.
- Validating processed datasets.
- Preserving anonymous transactions for overall sales analysis.

Separate datasets were prepared for sales analysis, customer analytics, and return analysis.

## Key Business Metrics

| Metric | Result |
|---|---:|
| Gross Revenue | GBP 10,642,110.80 |
| Estimated Net Revenue | GBP 9,748,131.07 |
| Return Value | GBP 893,979.73 |
| Return Value Rate | 8.40% |
| Total Sales Orders | 19,960 |
| Identified Customers | 4,338 |
| Total Units Sold | 5,572,420 |
| Average Order Value | GBP 533.17 |
| Repeat Customers | 2,845 |
| Repeat Purchase Rate | 65.58% |

## Exploratory Data Analysis

Exploratory analysis was performed to investigate:

- Monthly revenue trends.
- Monthly order volume.
- Product performance by revenue and quantity.
- Revenue distribution across countries.
- Shopping activity by time and day.
- Order value distribution.
- Monthly returns and adjustments.

### Monthly Revenue

![Monthly Revenue](visualizations/01_monthly_revenue.png)

### Revenue by Country

![Revenue by Country](visualizations/05_revenue_by_country.png)

### Shopping Activity

![Shopping Activity](visualizations/06_shopping_activity.png)

## SQL Analytics

The processed data was stored in a SQLite relational database.

SQL analysis was used to answer business questions related to revenue, customer behavior, product performance, and sales trends.

The SQL queries and exported results are available in the `sql/` directory.

## RFM Customer Segmentation

Customers were segmented using the RFM methodology:

- Recency: Days since the last observed purchase.
- Frequency: Number of unique sales orders.
- Monetary: Total gross customer spending.

Reference date: December 10, 2011.

A total of 4,338 customers were classified into 10 behavioral segments.

| Segment | Customers | Revenue Share |
|---|---:|---:|
| Champions | 911 | 63.87% |
| Loyal Customers | 381 | 9.27% |
| At Risk | 670 | 8.27% |
| Potential Loyalists | 484 | 6.56% |
| Need Attention | 599 | 4.38% |
| Can't Lose Them | 147 | 3.93% |
| Hibernating | 370 | 1.52% |
| Lost | 540 | 1.35% |
| Promising | 169 | 0.60% |
| New Customers | 67 | 0.26% |

### RFM Customer Distribution

![RFM Distribution](visualizations/09_rfm_customer_distribution.png)

### Revenue by Customer Segment

![RFM Revenue](visualizations/10_rfm_segment_revenue.png)

### Key RFM Findings

- Champions represent 21% of identified customers but generate 63.87% of their gross revenue.
- At Risk and Can't Lose Them segments contain 817 customers.
- These two segments represent more than GBP 1.08 million in historical gross spending.
- Potential Loyalists represent an opportunity for improving repeat purchases.

## Cohort and Retention Analysis

Customers were grouped according to the month of their first observed purchase.

The analysis includes 12 monthly cohorts and 4,297 customers.

Only complete calendar months from December 2010 to November 2011 were included.

| Retention Period | Weighted Retention |
|---|---:|
| Month 1 | 23.65% |
| Month 3 | 26.92% |
| Month 6 | 28.73% |
| Month 9 | 35.79% |
| Month 11 | 50.28% |

### Cohort Retention Heatmap

![Cohort Retention](visualizations/13_cohort_retention_heatmap.png)

### Weighted Retention Curve

![Retention Curve](visualizations/14_retention_curve.png)

Later retention periods include fewer eligible cohorts. Therefore, higher retention rates at longer horizons do not necessarily indicate improved retention across the entire customer base.

## Power BI Dashboard

The interactive Power BI report consists of four analytical pages.

### Page 1 - Executive Overview

Provides an overview of revenue, orders, customer metrics, monthly sales trends, and leading international markets.

![Executive Overview](screenshots/01_executive_overview.png)

### Page 2 - Sales & Product Performance

Analyzes monthly order volume, return values, and the top 10 merchandise products by gross revenue.

![Sales Performance](screenshots/02_sales_performance.png)

### Page 3 - Customer Segmentation

Visualizes RFM customer segments, revenue contribution, average purchasing behavior, and targeted marketing recommendations.

![Customer Segmentation](screenshots/03_customer_segmentation.png)

### Page 4 - Customer Retention

Includes a cohort retention heatmap, weighted retention curve, monthly customer acquisition, and retention KPIs.

![Customer Retention](screenshots/04_customer_retention.png)

## Key Business Insights

### Revenue Concentration

The United Kingdom accounts for approximately 84.59% of total gross revenue, indicating a strong dependence on the domestic market.

### Seasonal Performance

November 2011 was the strongest complete month, generating approximately GBP 1.50 million in gross revenue.

### Customer Loyalty

Approximately 65.58% of identified purchasing customers placed more than one sales order during the observation period.

### High-Value Customers

Champions generated approximately GBP 5.68 million in gross revenue, highlighting the importance of retaining valuable customers.

### Customer Retention

Only 23.65% of eligible cohort customers made a purchase in the month following their first observed purchase.

### Returns and Adjustments

Return value represents approximately 8.40% of gross revenue, highlighting the importance of investigating return-related business processes.

## Business Recommendations

| Business Area | Recommendation |
|---|---|
| Customer Loyalty | Introduce VIP rewards and loyalty programs for high-value customers. |
| Customer Reactivation | Develop targeted win-back campaigns for at-risk customers. |
| Customer Retention | Introduce personalized second-purchase incentives. |
| Product Management | Prioritize high-performing merchandise and investigate return patterns. |
| International Growth | Evaluate expansion opportunities in existing international markets. |
| Inventory Planning | Prepare inventory and marketing campaigns for seasonal demand. |

## Project Structure

    ecommerce-sales-customer-analytics/
    |
    |-- data/
    |   |-- raw/
    |   |-- processed/
    |
    |-- database/
    |
    |-- dashboard/
    |   |-- ecommerce_analytics.pbix
    |
    |-- screenshots/
    |   |-- 01_executive_overview.png
    |   |-- 02_sales_performance.png
    |   |-- 03_customer_segmentation.png
    |   |-- 04_customer_retention.png
    |
    |-- sql/
    |   |-- analysis.sql
    |   |-- results/
    |
    |-- src/
    |   |-- data_inspection.py
    |   |-- data_cleaning.py
    |   |-- exploratory_analysis.py
    |   |-- create_database.py
    |   |-- sql_analysis.py
    |   |-- rfm_analysis.py
    |   |-- cohort_analysis.py
    |   |-- create_color_legend.py
    |
    |-- visualizations/
    |-- requirements.txt
    |-- .gitignore
    |-- README.md

## How to Run the Project

### 1. Install dependencies

    pip install -r requirements.txt

### 2. Download the dataset

Download the Online Retail dataset from the UCI Machine Learning Repository.

Save the Excel file as:

    data/raw/online_retail.xlsx

### 3. Run the analytical pipeline

    python src/data_inspection.py
    python src/data_cleaning.py
    python src/exploratory_analysis.py
    python src/create_database.py
    python src/sql_analysis.py
    python src/rfm_analysis.py
    python src/cohort_analysis.py
    python src/create_color_legend.py

### 4. Open the Power BI report

Open `dashboard/ecommerce_analytics.pbix` using Microsoft Power BI Desktop.

If necessary, update the CSV source paths in Power Query to match your local project directory before refreshing the data.

## Methodology and Limitations

- The dataset represents historical transactions from a single online retailer.
- Anonymous transactions are included in overall sales analysis but excluded from customer-level segmentation.
- Revenue is not equivalent to profit because product cost information is unavailable.
- Net revenue is estimated by subtracting return and adjustment values from gross revenue.
- December 2011 contains incomplete monthly data.
- Customer acquisition is based on first observed purchases rather than verified lifetime acquisition dates.
- RFM segments represent historical purchasing behavior and are not predictive churn classifications.
- Product classification is based on a stock-code heuristic.
- Later retention horizons include fewer eligible cohorts.
- The dashboard provides descriptive analytics rather than causal conclusions.

## Author

Aldiyar Nassyrov

Computer Science Student

Interests: Data Analytics, Business Intelligence, SQL, Python and Data Science.

## Acknowledgements

Dataset provided by the UCI Machine Learning Repository.

This project was developed for educational and professional portfolio purposes.
