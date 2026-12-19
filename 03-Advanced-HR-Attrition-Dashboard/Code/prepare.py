"""Cleans the IBM HR data and draws a layout preview of the dashboard."""
from pathlib import Path
import pandas as pd, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
R = Path(__file__).resolve().parent.parent
d = pd.read_csv(R/"Dataset"/"WA_Fn-UseC_-HR-Employee-Attrition.csv", encoding="utf-8-sig")
d = d.drop(columns=["EmployeeCount","Over18","StandardHours"])
d["AttritionFlag"] = d.Attrition.eq("Yes").astype(int)
def band(name, col, bins, labels):
    d[name] = pd.cut(d[col], bins, labels=labels).astype(str)
    d[name+"Sort"] = pd.cut(d[col], bins, labels=False) + 1
band("AgeBand","Age",[17,25,35,45,60],["18-25","26-35","36-45","46-60"])
band("TenureBand","YearsAtCompany",[-1,2,5,10,50],["0-2 yrs","3-5 yrs","6-10 yrs","11+ yrs"])
band("IncomeBand","MonthlyIncome",[0,3000,6000,10000,99999],["Up to 3K","3K-6K","6K-10K","Above 10K"])
d["JobSatisfactionLabel"] = d.JobSatisfaction.map({1:"1 Low",2:"2 Medium",3:"3 High",4:"4 Very High"})
d.to_csv(R/"Dataset"/"hr_cleaned.csv", index=False)

fig = plt.figure(figsize=(16,9), facecolor="#f3f5f8")
gs = fig.add_gridspec(3,3, height_ratios=[.45,1,1], left=.135,right=.98,top=.9,bottom=.06,hspace=.4,wspace=.68)
fig.text(.02,.955,"HR Attrition: Executive Overview",fontsize=21,weight="bold",color="#16324f")
fig.text(.98,.955,"Slicers: Department | Job Role | Gender | OverTime",ha="right",fontsize=11,color="#555")
k = gs[0,:].subgridspec(1,5,wspace=.08)
cards=[("Employees",f"{len(d):,}"),("Employees left",f"{d.AttritionFlag.sum()}"),("Attrition rate",f"{d.AttritionFlag.mean():.1%}"),
       ("Avg monthly income",f"{d.MonthlyIncome.mean():,.0f}"),("Avg years at company",f"{d.YearsAtCompany.mean():.1f}")]
for i,(t,v) in enumerate(cards):
    a=fig.add_subplot(k[i]); a.set_xticks([]); a.set_yticks([])
    for s in a.spines.values(): s.set_visible(False)
    a.text(.5,.62,v,ha="center",va="center",fontsize=24,weight="bold",color="#16324f"); a.text(.5,.18,t,ha="center",fontsize=11,color="#555")
def chart(pos,col,title,sort=None):
    a=fig.add_subplot(pos); g=d.groupby(col).AttritionFlag.mean()*100
    if sort: g=g.reindex(d.sort_values(sort)[col].unique())
    else: g=g.sort_values()
    avg=d.AttritionFlag.mean()*100
    a.barh(g.index.astype(str),g.values,color=["#c8503c" if v>avg else "#8fa6bf" for v in g.values])
    if sort: a.invert_yaxis()
    for i,v in enumerate(g.values): a.text(v+.5,i,f"{v:.1f}%",va="center",fontsize=9)
    a.axvline(avg,ls=":",color="#333"); a.set_title(title,loc="left",weight="bold"); a.set_xticks([]); a.set_xlim(0,g.max()*1.22)
    for s in ["top","right","bottom"]: a.spines[s].set_visible(False)
chart(gs[1,0],"Department","Attrition by department")
chart(gs[1:,1],"JobRole","Attrition by job role")
chart(gs[1,2],"OverTime","Attrition by overtime")
chart(gs[2,0],"TenureBand","Attrition by tenure","TenureBandSort")
chart(gs[2,2],"IncomeBand","Attrition by monthly income","IncomeBandSort")
fig.savefig(R/"Dashboard"/"layout_preview.png",dpi=120)
