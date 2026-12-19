# Advanced Level: HR Attrition Dashboard

## Question
Where is attrition high, and what should HR do first?

## Dataset
IBM HR Analytics Employee Attrition (a fictional dataset created by IBM data scientists): 1,470 employees, 35 columns.

## Preparation
No missing values or duplicate rows. Removed three constant columns (EmployeeCount, Over18, StandardHours). Added an attrition flag, age, tenure and income bands with sort columns, and satisfaction labels.

## KPIs
Employees (1,470), employees left (237), attrition rate (16.1%), average monthly income (6,503), average years at company (7.0).

## Insights
| Group | Attrition | Left / total |
|---|---|---|
| Overtime / no overtime | 30.5% / 10.4% | 127/416, 110/1,054 |
| Overtime and income up to 3K | 56.1% | 64/114 |
| Sales Representatives | 39.8% | 33/83 |
| Laboratory Technicians | 23.9% | 62/259 |
| Tenure 0-2 years | 29.8% | 102/342 |
| Age 18-25 | 35.8% | 44/123 |
| No stock options | 24.4% | 154/631 |
| Frequent travel | 24.9% | 69/277 |

These are associations. Factors such as age, income, job level and tenure overlap, so none is proven to cause attrition on its own.

## Recommendations
1. Review overtime, starting with employees earning up to 3K; track monthly overtime and attrition.
2. Review pay and career paths for Sales Representatives and Laboratory Technicians.
3. Strengthen the first two years: onboarding, mentoring and check-ins at 3, 6 and 12 months.
4. Pilot stock options for eligible early-career staff and compare with a similar group.
5. Review travel load for frequent travellers.

## Limitations
Fictional data, a single snapshot with no exit dates or exit reasons, so trends over time cannot be shown. Some groups are small.
