# Intermediate Level: Customer and Revenue Performance Analysis

## Business question
Where does revenue come from, is growth healthy, and what should the business change?

## Dataset
Sample Superstore (US and Canada retail sample data, order dates 2023-2026): 10,192 order lines after cleaning, 804 customers, 5,111 orders.

## Tools
Python: pandas, matplotlib, seaborn, openpyxl, reportlab.

## Analysis
Data cleaning, yearly KPIs, new vs returning revenue, retention, repeat purchases, RFM segmentation, inactivity, revenue concentration, seasonality, product, discount, segment and region performance.

## Key findings
- Sales $2.33M, profit $292K, margin 12.6%
- 2026 sales up 21%, driven mainly by order frequency; average order value down 6%
- Retention rose from 73.7% to 87.7%, but new customers fell from 131 (2024) to 11 (2026)
- Top 20% of customers give 48% of sales
- 219 at-risk valuable customers account for 37% of lifetime sales
- Lines discounted above 20% lost $136K
- Central margin is 7.9%, linked to heavy discounting; West return rate is 11.6%

## Recommendations
Control discounts above 20%, win back at-risk customers, fix loss-making sub-categories, restart acquisition, raise order value, plan for seasonal peaks and record return reasons.

## Files
- `Report/Customer_Revenue_Report.pdf`: full report
- `Code/analysis.py`: cleaning, analysis and charts
- `Code/build_report.py`: PDF report
- `Charts/`: chart images
- `Output/analysis_tables.xlsx`: summary tables
- `Output/win_back_list.csv`: at-risk valuable customers
- `Dataset/`: raw and cleaned data

## Run
    pip install pandas matplotlib seaborn openpyxl reportlab xlrd
    python Code/analysis.py
    python Code/build_report.py
