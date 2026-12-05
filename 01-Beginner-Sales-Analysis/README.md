# Beginner Level: Superstore Sales Dashboard

## Dataset
Sample Superstore (sample retail data, US and Canada, order dates 2023-2026): orders, sales, profit, discounts and returns.

## Tools
Excel workbook, prepared with Python (pandas, openpyxl). Summary tables use SUMIFS formulas.

## Cleaning
- Checked missing values (none)
- Removed 2 repeat rows (identical except Row ID), leaving 10192
- Restored leading zeros in postal codes
- Added Year, Month, Shipping Days, Returned and Order Count columns

## Key metrics
Sales, Profit, Profit Margin, Orders, Average Order Value, Units Sold, Returned Orders, Return Rate

## Insights and recommendations
- **Sales are growing:** 2026 sales $745.6K, up 21% on 2025 and 51% on 2023; 2024 dipped about 4%. Demand is rising; plan stock and staffing for growth.
- **Margin has stopped improving:** Margin: 10.5% (2023), 13.1%, 13.5%, 12.9% (2026). Track margin along with sales.
- **Furniture earns very little:** $754K sales but only 2.6% margin; Technology 17.4%, Office Supplies 17.2%. Review furniture pricing and costs.
- **Some sub-categories lose money:** Tables -$17.8K, Bookcases -$3.6K, Supplies -$1.2K. Review discounts and supplier costs for these.
- **High discounts go with losses:** Lines discounted above 20% total -$136K profit; undiscounted lines +$327K. Require approval for discounts above 20%.
- **Sales are seasonal:** September, November and December give about 43% of sales; February is lowest. Build inventory before September; promote in slow months.
- **Regions differ:** West leads ($740K, 15.0% margin); Central margin is 7.9%; South has lowest sales ($392K). Investigate Central discounting; grow South.
- **Customer segments:** Consumer is largest ($1.17M) but lowest margin (11.6%); Home Office 14.0%. Test upselling to Consumer buyers.

## Files
- Dataset/sample_-_superstore.xls: raw data
- Dashboard/Superstore_Sales_Dashboard.xlsx: dashboard, analysis, insights and cleaned data
- Dashboard/dashboard.jpeg:dashboard screenshot
