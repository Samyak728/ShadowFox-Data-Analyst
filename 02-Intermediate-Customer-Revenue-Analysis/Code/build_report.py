"""Builds the PDF report. Run analysis.py first (this script re-runs it to get the tables)."""
import runpy, io, contextlib
from pathlib import Path
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image, Table, TableStyle, KeepTogether, CondPageBreak
with contextlib.redirect_stdout(io.StringIO()):
    g = runpy.run_path(str(Path(__file__).with_name("analysis.py")))
ROOT = g["ROOT"]; (ROOT/"Report").mkdir(exist_ok=True)
S = getSampleStyleSheet()
for n in ("BodyText",): S[n].fontSize=10; S[n].leading=14
S["Heading2"].keepWithNext = 1; S["Heading2"].textColor = colors.HexColor("#1f4e86")
story=[]
def H(t): story.append(Paragraph(t,S["Heading2"]))
def P(t): story.extend([Paragraph(t,S["BodyText"]),Spacer(1,5)])
def B(items):
    for i in items: story.append(Paragraph(i,S["BodyText"],bulletText="•"))
    story.append(Spacer(1,6))
def I(n,w=440):
    im=Image(str(ROOT/"Charts"/n)); r=w/im.imageWidth; im.drawWidth=w; im.drawHeight=im.imageHeight*r
    story.extend([im,Spacer(1,8)])
cell=S["BodyText"].clone("cell",fontSize=8.5,leading=11)
head=cell.clone("head",textColor=colors.white,fontName="Helvetica-Bold")
def T(rows,widths):
    t=Table([[Paragraph(str(x),head if i==0 else cell) for x in r] for i,r in enumerate(rows)],colWidths=widths,repeatRows=1)
    t.setStyle(TableStyle([("BACKGROUND",(0,0),(-1,0),colors.HexColor("#1f4e86")),("GRID",(0,0),(-1,-1),.4,colors.HexColor("#c5ccd6")),("VALIGN",(0,0),(-1,-1),"TOP")]))
    story.extend([KeepTogether([t]),Spacer(1,9)])

story.append(Paragraph("Customer and Revenue Performance Analysis",S["Title"]))
P("ShadowFox Data Analyst Internship, Intermediate Level | Samyak")
H("1. Summary")
P("The question: <b>where does revenue come from, is growth healthy, and what should the business change?</b>")
B(["Sales of $2.33M and profit of $292K (12.6% margin) from 804 customers and 5,111 orders, 2023-2026.",
 "2026 sales rose 21% on 2025, mainly because customers ordered more often (+19%). Active customers rose 8% and average order value fell 6%.",
 "Growth depends on existing customers: first-time buyers brought only $7.5K (1%) of 2026 sales.",
 "Order lines discounted above 20% lost $136K in total.",
 "219 valuable but less recently active customers account for 37% of lifetime sales."])
H("2. Data and preparation")
P("Source: Sample Superstore (US and Canada retail), Orders and Returns sheets. It has customer IDs, order dates, products, regions, discounts and profit over four years, which allows retention, segmentation and margin analysis. It is sample data, and its order dates run to 30 December 2026, so treat findings as a demonstration of method.")
B(["Removed 2 repeat rows (identical except Row ID): 10,194 to 10,192 lines. No missing values in Orders.",
 "Restored leading zeros in US postal codes.",
 "Added year, month, discount band, new/returning flag and returned-order flag.",
 "Built one row per customer with recency, frequency and monetary value (RFM)."])
H("3. Metrics and why they were chosen")
T([["Metric","Definition","Why it matters"],
 ["Profit margin","Profit / sales","Shows whether sales are worth having"],
 ["Average order value","Sales / distinct orders","Separates basket size from order count"],
 ["Repeat customer rate","Customers with 2+ orders / all customers","Basic loyalty measure"],
 ["Year-on-year retention","Share of one year's buyers who buy the next year","Shows churn-like loss"],
 ["Revenue concentration","Sales share of the largest customers","Shows dependency risk"],
 ["RFM","Recency, frequency, sales; each scored 1-4 by quartile","Prioritises customer actions"]],[110,190,160])
P("RFM groups: <b>Champions</b> R, F and M all 3-4; <b>Loyal</b> R and F 3-4, M 1-2; <b>Recent, low frequency</b> R 3-4, F 1-2; <b>At risk (valuable)</b> R 1-2 with F or M 3-4; <b>Hibernating</b> all other customers. Recency is measured from the day after the last order in the data. Tied values are split by row order.")

story.append(CondPageBreak(180))
H("4. Revenue trend and customer retention")
T([["Year","Sales","Margin","Orders","Customers","Orders per customer","Avg order value"],
 *[[y,f"${r.Sales/1000:,.1f}K",f"{r['Margin %']:.1f}%",int(r.Orders),int(r.Customers),f"{r['Orders per customer']:.2f}",f"${r.AOV:,.0f}"] for y,r in g["yr"].iterrows()]],[45,70,55,50,65,90,85])
I("01_new_vs_returning.png")
B(["Retention improved: 73.7% (2023 to 2024), 79.5% (2024 to 2025), 87.7% (2025 to 2026).",
 "New customers fell from 131 in 2024 to 57 in 2025 and 11 in 2026. 2023 is the first year of data, so every 2023 buyer counts as new.",
 "<b>Possible reason:</b> acquisition may have slowed, or this sample draws from a nearly fixed customer list. Marketing data would be needed to tell these apart.",
 "2026 margin slipped to 12.9% from 13.5%: profit grew 16% against 21% sales growth."])
I("02_seasonality.png")
P("The fourth quarter gives 38% of four-year sales and the first quarter 16%. September, November and December are consistent peaks. Year-end and back-to-work buying are plausible causes, but the data does not record why customers bought.")

H("5. Customer behaviour and revenue concentration")
P("98.5% of customers ordered more than once over four years, with 6.4 orders each on average. The median gap between a customer's orders is 127 days; a quarter of gaps exceed 264 days.")
I("04_order_frequency.png",390); I("03_pareto.png",390)
P("Concentration is low. The top 20% of customers give 48% of sales, about 49% of customers are needed to reach 80%, and the top 10 give only 6.6%. Losing one account would not be critical. However, 159 customers are loss-making over their lifetime (combined -$71.5K), so high sales alone should not define a good customer.")
I("05_rfm.png",410)
T([["RFM group","Customers","Share of sales","Avg days since order","Suggested action"],
 *[[n,int(r.Customers),f"{r['Sales share %']:.1f}%",f"{r.AvgRecency:.0f}",{"At risk (valuable)":"Personal win-back contact","Champions":"Early access, service priority","Recent, low frequency":"Follow-up offer for next order","Hibernating":"Low-cost email only","Loyal":"Cross-sell higher-value items"}[n]] for n,r in g["rfm"].iterrows()]],[115,60,70,80,135])
P("Churn-like pattern: 100 customers (12%) have not ordered for over 365 days; their lifetime sales are $209K. This is inactivity, not confirmed churn. The at-risk group averages 212 days since the last order, above the 127-day median gap but within the range of many normal gaps.")

H("6. Products, discounts, segments and regions")
I("06_subcategory_profit.png",390)
P("Furniture sells $754K at a 2.6% margin, against about 17% for Technology and Office Supplies. Tables (-$17.8K), Bookcases (-$3.6K) and Supplies (-$1.2K) lose money. Copiers ($56.1K) and Phones ($45.1K) are the largest profit sources.")
I("07_discount_margin.png",390)
P("Margin is 29.6% with no discount, 11.9% at 1-20%, and negative above 20%. For Tables, lines discounted above 20% lost $30.8K, more than the sub-category's whole net loss. This is a strong association, not proof: deep discounts may be used on stock that was already hard to sell. Supplies loses money without deep discounts, so its costs or prices need a separate check.")
T([["Customer segment","Sales","Margin","Avg order value","Customers"],
 *[[n,f"${r.Sales/1000:,.0f}K",f"{r['Margin %']:.1f}%",f"${r.AOV:,.0f}",int(r.Customers)] for n,r in g["seg"].iterrows()]],[140,80,70,100,70])
P("Consumer is the largest segment but has the lowest margin and order value. The gaps between segments are modest, so discount policy is a bigger lever than segment choice.")
I("08_region.png",440)
P("Central has the weakest margin (7.9%) and the most lines discounted above 20% (27.7%). On lines at 20% or less its margin is 24.7%, close to East (25.3%), so deep discounting largely explains the gap. West has the best margin but an 11.6% order return rate, against about 3% elsewhere; return reasons should be collected.")

H("7. Recommendations")
T([["Priority","Action","Evidence","Measure of success"],
 ["1","Require approval for discounts above 20%; pilot in Central first","Those lines lost $136K","Central margin; share of lines above 20%; sales volume"],
 ["2","Run a win-back campaign for at-risk valuable customers (Output/win_back_list.csv), with a control group left uncontacted","219 customers, 37% of lifetime sales","Reorder rate within 90 days against control"],
 ["3","Reprice or renegotiate Tables, Bookcases and Supplies","Combined loss of $22.6K","Sub-category margin above zero"],
 ["4","Restart acquisition: referrals and first-order offers within the 20% cap","New customers 131, 57, 11","New customers per quarter; their second-order rate"],
 ["5","Raise order value with bundles and add-ons","Average order value $496 to $433","Average order value at stable margin"],
 ["6","Stock up before September; test campaigns in January and February","Q4 38% of sales, Q1 16%","Stock-outs; Q1 sales"],
 ["7","Record return reasons, starting in West","11.6% return rate","West return rate"]],[45,185,110,120])
P("The $136K loss is not a guaranteed gain from a discount cap: some of those sales would be lost, and others might still lose money at 20%. A controlled pilot should measure the real effect.")
H("8. Limitations")
B(["Sample data, with no marketing spend, cost breakdown, stock levels or return reasons.",
 "Return flags apply to whole orders, so returned value cannot be measured by line.",
 "Four years of history; first-year customers cannot be separated into new and existing.",
 "Findings are descriptive. Causes suggested here need testing."])
def foot(c,d): c.setFont("Helvetica",8); c.drawRightString(A4[0]-55,28,str(d.page))
SimpleDocTemplate(str(ROOT/"Report"/"Customer_Revenue_Report.pdf"),pagesize=A4,leftMargin=55,rightMargin=55,topMargin=48,bottomMargin=48).build(story,onFirstPage=foot,onLaterPages=foot)
