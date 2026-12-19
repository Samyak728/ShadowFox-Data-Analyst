# Power BI build steps (Power BI Desktop, Windows)

## 1. Load and check
1. Get data > Text/CSV > `Dataset/hr_cleaned.csv` > Transform Data.
2. Check number columns are Whole number and text columns are Text. Close & Apply.
3. In Table view, select AgeBand > Sort by column > AgeBandSort. Repeat for TenureBand and IncomeBand.

## 2. Measures
Add the measures in `DAX_Measures.txt`. Format the rate, gap and share measures as percentage, 1 decimal.

## 3. Page 1: Executive Overview (compare with layout_preview.png)
| Area | Visual | Fields |
|---|---|---|
| Top row | 5 cards | Employees, Employees Left, Attrition Rate, Avg Monthly Income, Avg Tenure |
| Header right | 4 dropdown slicers | Department, JobRole, Gender, OverTime |
| Left, upper | Clustered bar | Department, Attrition Rate |
| Centre | Clustered bar | JobRole, Attrition Rate (sort descending) |
| Right, upper | Clustered bar | OverTime, Attrition Rate |
| Left, lower | Clustered column | TenureBand, Attrition Rate |
| Right, lower | Clustered column | IncomeBand, Attrition Rate |

For each chart: Format > Bars/Columns > Color > fx > Field value > Bar Colour. Turn data labels on. Add Employees to Tooltips.

## 4. Page 2: Risk Drivers
- Matrix: rows OverTime, columns IncomeBand (values Attrition Rate and Employees), with background colour formatting on the rate.
- Bar charts: BusinessTravel, MaritalStatus, StockOptionLevel, JobSatisfactionLabel, WorkLifeBalance, AgeBand.
- Decomposition tree: Analyze = Employees Left; Explain by = Department, JobRole, OverTime, IncomeBand. This gives drill-down.

## 5. Drill-through page: Employee Detail
Add JobRole to the Drill through well. Table: EmployeeNumber, JobRole, OverTime, MonthlyIncome, YearsAtCompany, JobSatisfaction, Attrition.

## 6. Finish
Sync slicers (View > Sync slicers), test each filter, then save as `Dashboard/HR_Attrition_Dashboard.pbix`. Export screenshots of the pages into `Dashboard/`.

## Why these visuals
Cards give the headline at a glance. Bars compare rates across groups and fit long role names. The matrix shows two factors together. The decomposition tree lets a manager drill into leavers. Slicers let each department head see their own area.
