"""Customer and revenue analysis of Sample Superstore. Run from any folder."""
from pathlib import Path
import pandas as pd, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt, seaborn as sns
from matplotlib.ticker import FuncFormatter

ROOT = Path(__file__).resolve().parent.parent
CH, OUT = ROOT/"Charts", ROOT/"Output"
CH.mkdir(exist_ok=True); OUT.mkdir(exist_ok=True)
SRC = ROOT/"Dataset"/"sample_-_superstore.xls"

# 1. Load and clean
raw = pd.read_excel(SRC, sheet_name="Orders", dtype={"Postal Code": str})
returns = pd.read_excel(SRC, sheet_name="Returns")
df = raw[~raw.drop(columns="Row ID").duplicated()].copy()
us = df["Country/Region"].eq("United States")
df.loc[us, "Postal Code"] = df.loc[us, "Postal Code"].str.replace(r"\.0$", "", regex=True).str.zfill(5)
df["Year"] = df["Order Date"].dt.year
df["Month"] = df["Order Date"].dt.month
df["Returned"] = df["Order ID"].isin(returns["Order ID"])
df.to_csv(ROOT/"Dataset"/"superstore_cleaned.csv", index=False)
tables = {}
def pct(a, b): return a / b * 100

def perf(col):
    g = df.groupby(col).agg(Sales=("Sales","sum"), Profit=("Profit","sum"), Orders=("Order ID","nunique"),
                            Customers=("Customer ID","nunique"), AvgDiscount=("Discount","mean"))
    g["Margin %"] = pct(g.Profit, g.Sales); g["AOV"] = g.Sales / g.Orders
    return g.sort_values("Sales", ascending=False)

# 2. Yearly KPIs and new vs returning revenue
yr = df.groupby("Year").agg(Sales=("Sales","sum"), Profit=("Profit","sum"), Orders=("Order ID","nunique"),
                            Customers=("Customer ID","nunique"))
yr["Margin %"] = pct(yr.Profit, yr.Sales); yr["AOV"] = yr.Sales/yr.Orders
yr["Orders per customer"] = yr.Orders/yr.Customers; yr["Sales per customer"] = yr.Sales/yr.Customers
df["First Year"] = df.groupby("Customer ID")["Year"].transform("min")
df["Type"] = (df.Year == df["First Year"]).map({True:"New", False:"Returning"})
nr = df.pivot_table(index="Year", columns="Type", values="Sales", aggfunc="sum").fillna(0)
ids = df.groupby("Year")["Customer ID"].apply(set)
ret = pd.DataFrame([{"From":y, "To":y+1, "Customers":len(ids[y]), "Retained":len(ids[y]&ids[y+1]),
                     "Retention %":pct(len(ids[y]&ids[y+1]), len(ids[y]))} for y in ids.index[:-1]]).set_index("From")
new = df.groupby("First Year")["Customer ID"].nunique()

# 3. Customers, repeat behaviour, RFM, inactivity
asof = df["Order Date"].max() + pd.Timedelta(days=1)
c = df.groupby("Customer ID").agg(Name=("Customer Name","first"), Segment=("Segment","first"),
      First=("Order Date","min"), Last=("Order Date","max"), Frequency=("Order ID","nunique"),
      Monetary=("Sales","sum"), Profit=("Profit","sum"), AvgDiscount=("Discount","mean"))
c["Recency"] = (asof - c.Last).dt.days
def score(s, asc=True): return pd.qcut(s.rank(method="first", ascending=asc), 4, labels=False) + 1
c["R"] = score(c.Recency, False); c["F"] = score(c.Frequency); c["M"] = score(c.Monetary)
def label(x):
    if x.R >= 3 and x.F >= 3 and x.M >= 3: return "Champions"
    if x.R >= 3 and x.F >= 3: return "Loyal"
    if x.R >= 3: return "Recent, low frequency"
    if x.F >= 3 or x.M >= 3: return "At risk (valuable)"
    return "Hibernating"
c["RFM Group"] = c.apply(label, axis=1)
rfm = c.groupby("RFM Group").agg(Customers=("Name","size"), Sales=("Monetary","sum"), Profit=("Profit","sum"),
        AvgRecency=("Recency","mean"), AvgOrders=("Frequency","mean")).sort_values("Sales", ascending=False)
rfm["Sales share %"] = pct(rfm.Sales, rfm.Sales.sum())
freq = pd.cut(c.Frequency, [0,1,3,6,9,99], labels=["1","2-3","4-6","7-9","10+"])
fq = c.groupby(freq, observed=False).agg(Customers=("Name","size"), Sales=("Monetary","sum"))
inact = pd.cut(c.Recency, [0,90,180,365,99999], labels=["0-90 days","91-180","181-365","Over 365"])
ia = c.groupby(inact, observed=False).agg(Customers=("Name","size"), LifetimeSales=("Monetary","sum"))
orders = df.groupby(["Customer ID","Order ID"])["Order Date"].min().reset_index().sort_values(["Customer ID","Order Date"])
gap = orders.groupby("Customer ID")["Order Date"].diff().dt.days.dropna()

# 4. Concentration
s = c.Monetary.sort_values(ascending=False); cum = s.cumsum()/s.sum()
top20 = int(round(len(s)*.2)); n80 = int((cum < .8).sum()+1)
loss = c[c.Profit < 0]

# 5. Products, segments, regions, discounts, seasonality
cat, sub, seg, reg = perf("Category"), perf("Sub-Category"), perf("Segment"), perf("Region")
df["Discount Band"] = pd.cut(df.Discount, [-.01,0,.2,.4,1], labels=["No discount","1-20%","21-40%","Over 40%"])
disc = df.groupby("Discount Band", observed=False).agg(Lines=("Sales","size"), Sales=("Sales","sum"), Profit=("Profit","sum"))
disc["Margin %"] = pct(disc.Profit, disc.Sales)
df["High"] = df.Discount > .2
regd = df.groupby("Region").agg(HighShare=("High","mean")); regd["HighShare"] *= 100
reg = reg.join(regd)
within = df[~df.High].groupby("Region")[["Profit","Sales"]].sum(); reg["Margin % at <=20% disc"] = pct(within.Profit, within.Sales)
subh = df[df.High].groupby("Sub-Category").Profit.sum()
sub["Profit on >20% disc lines"] = subh.reindex(sub.index).fillna(0)
mon = df.pivot_table(index="Month", columns="Year", values="Sales", aggfunc="sum")
qtr = df.groupby(df["Order Date"].dt.quarter).Sales.sum()
ret_ord = df.groupby("Order ID").Returned.first()
reg["Return rate %"] = df.groupby(["Region","Order ID"]).Returned.first().groupby("Region").mean()*100

# Decomposition of 2025 -> 2026 growth
a, b = yr.loc[2025], yr.loc[2026]
growth = {k: pct(b[k]-a[k], a[k]) for k in ["Sales","Customers","Orders per customer","AOV","Profit"]}

kpi = pd.Series({"Sales":df.Sales.sum(), "Profit":df.Profit.sum(), "Margin %":pct(df.Profit.sum(),df.Sales.sum()),
 "Orders":df["Order ID"].nunique(), "Customers":len(c), "Repeat customer rate %":pct((c.Frequency>1).sum(),len(c)),
 "Orders per customer":c.Frequency.mean(), "Median days between orders":gap.median(),
 "Top 20% customers sales share %":pct(s.iloc[:top20].sum(),s.sum()), "Customers for 80% of sales %":pct(n80,len(s)),
 "Top 10 customers share %":pct(s.iloc[:10].sum(),s.sum()), "Loss-making customers":len(loss),
 "Loss-making customers profit":loss.Profit.sum(), "Return rate % (orders)":ret_ord.mean()*100})

tables = {"KPIs":kpi.to_frame("Value"), "Yearly":yr, "New vs Returning":nr, "Retention":ret, "New Customers":new.to_frame("New customers"),
 "RFM Groups":rfm, "Order Frequency":fq, "Inactivity":ia, "Category":cat, "Sub-Category":sub, "Customer Segment":seg,
 "Region":reg, "Discount Bands":disc, "Monthly Sales":mon, "Customer RFM":c.sort_values("Monetary",ascending=False)}
with pd.ExcelWriter(OUT/"analysis_tables.xlsx", engine="openpyxl") as w:
    for n,t in tables.items():
        t.round({k:2 for k in t.select_dtypes("number").columns}).to_excel(w, sheet_name=n)
        ws = w.sheets[n]
        for col in ws.columns: ws.column_dimensions[col[0].column_letter].width = 22
c[c["RFM Group"]=="At risk (valuable)"].sort_values("Monetary",ascending=False).round({"Monetary":2,"Profit":2,"AvgDiscount":3}).to_csv(OUT/"win_back_list.csv")

# 6. Charts
BLUE, RED, GREY = "#2a6fbb", "#c8503c", "#b8bec6"
sns.set_theme(style="whitegrid", rc={"axes.titleweight":"bold","axes.titlesize":12})
K = FuncFormatter(lambda v,_: f"${v/1000:,.0f}K")
def save(n): plt.tight_layout(); plt.savefig(CH/n, dpi=170); plt.close()
def new_ax(h=3.6): return plt.subplots(figsize=(8,h))[1]
ax=new_ax(); nr[["Returning","New"]].plot.bar(stacked=True,ax=ax,color=[BLUE,"#f0a43a"],rot=0)
ax.yaxis.set_major_formatter(K); ax.set(title="Sales from new vs returning customers",xlabel=""); ax.legend(title="", loc="upper left"); save("01_new_vs_returning.png")
months=["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"]
ax=new_ax()
for y,col,lw in zip(mon.columns,["#c9ced6","#9aa6b5","#6f93bf",BLUE],[1.5,1.5,1.8,3]): ax.plot(months,mon[y],label=y,color=col,lw=lw,marker="o",ms=3)
ax.yaxis.set_major_formatter(K); ax.set_title("Monthly sales by year"); ax.legend(ncol=4); save("02_seasonality.png")
ax=new_ax(); ax.plot([i/len(s)*100 for i in range(1,len(s)+1)], cum*100, color=BLUE, lw=2.5)
ax.plot([0,100],[0,100],"--",color=GREY); ax.axvline(20,color=RED,ls=":"); ax.set(title="Revenue concentration across customers",xlabel="Customers, largest first (%)",ylabel="Cumulative sales (%)"); save("03_pareto.png")
def hbar(series,title,name,money=True,h=3.4):
    ax=new_ax(h); series=series.iloc[::-1]
    ax.barh(series.index.astype(str),series.values,color=[RED if v<0 else BLUE for v in series.values])
    if money: ax.xaxis.set_major_formatter(K)
    ax.set_title(title); save(name)
hbar(fq.Customers,"Customers by lifetime number of orders","04_order_frequency.png",False)
hbar(rfm.Sales,"Lifetime sales by RFM customer group","05_rfm.png")
hbar(sub.Profit.sort_values(ascending=False),"Profit by sub-category","06_subcategory_profit.png",h=5)
hbar(disc["Margin %"],"Profit margin (%) by discount band","07_discount_margin.png",False,3)
fig,axs=plt.subplots(1,2,figsize=(8,3.2))
for ax,col,t in zip(axs,["Margin %","HighShare"],["Profit margin (%)","Lines discounted above 20% (%)"]):
    v=reg[col]; ax.bar(v.index,v.values,color=BLUE); ax.set_title(t,fontsize=11)
    for i,x in enumerate(v.values): ax.text(i,x,f"{x:.1f}",ha="center",va="bottom",fontsize=9)
save("08_region.png")

for n,t in tables.items():
    if n!="Customer RFM": print("\n==",n,"\n",t.round(2).to_string())
print(growth, qtr/qtr.sum()*100, len(loss), gap.describe())
print(df[df.High].Profit.sum(), df[~df.High].Profit.sum())
