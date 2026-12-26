"""Optional: render a static project summary PNG for GitHub (requires matplotlib)."""
import csv
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter

ROOT = Path(__file__).resolve().parents[1]
with (ROOT / "reports/monthly_metrics.csv").open() as f:
    metrics = list(csv.DictReader(f))
all_rows = [r for r in metrics if r["department"] == "All departments"]
latest = all_rows[-1]
last12 = all_rows[-12:]
departments = [r for r in metrics if r["month_start"] == latest["month_start"] and r["department"] != "All departments"]
departments.sort(key=lambda r: float(r["trailing_12m_exit_pct"]))
with (ROOT / "reports/onboarding_cohorts.csv").open() as f:
    cohorts = list(csv.DictReader(f))
cohort = next(r for r in cohorts if r["month_start"] == latest["month_start"] and r["department"] == "All departments")
top = departments[-1]
ink, accent, loss, muted, bg = "#173B47", "#096B72", "#B84545", "#59717A", "#EDF2F5"
fig = plt.figure(figsize=(15, 9), facecolor=bg)
fig.text(.045, .94, "Workforce movement & retention", fontsize=27, color=ink, weight="semibold")
fig.text(.046, .90, "Fictional organization  |  Reporting period: January–December 2025", fontsize=13, color=muted)
fig.text(.046, .84, f"FOCUS AREA: {top['department']}  |  {float(top['trailing_12m_exit_pct']):.1f}% rolling exit rate vs {float(latest['trailing_12m_exit_pct']):.1f}% company-wide", fontsize=16, weight="bold", color=loss)
for x, label, val in zip((.055,.29,.52,.76),
                          ("Closing headcount", "December hires", "December exits", "12-month exit rate"),
                          (latest["closing_hc"], latest["hires"], latest["exits"], f"{float(latest['trailing_12m_exit_pct']):.1f}%")):
    fig.text(x,.755,label,fontsize=11,color=muted)
    fig.text(x,.705,val,fontsize=30,color=ink,weight="bold")
gs = fig.add_gridspec(2, 2, left=.155, right=.96, top=.64, bottom=.18, hspace=.50, wspace=.44)
ax1 = fig.add_subplot(gs[0,0]); ax2 = fig.add_subplot(gs[0,1]); ax3 = fig.add_subplot(gs[1,:])
for ax in (ax1,ax2,ax3):
    ax.set_facecolor("white")
    for spine in ax.spines.values(): spine.set_visible(False)
    ax.tick_params(axis="both",colors=muted,labelsize=9,length=0,pad=6)
    ax.grid(axis="y",alpha=.2,zorder=0)
months = [r["month_start"][5:7] for r in last12]
labels = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()
x = list(range(12))
hc = [int(r["closing_hc"]) for r in last12]
ax1.plot(x,hc,marker="o",color=accent,linewidth=2.4,markersize=4)
ax1.fill_between(x,hc,0,color=accent,alpha=.10)
ax1.set_ylim(0,max(hc)*1.12)
ax1.set_xticks(x[::2],labels[::2])
ax1.set_title("Closing headcount",loc="left",fontsize=16,color=ink,weight="semibold")
ax2.bar([i-.2 for i in x],[int(r["hires"]) for r in last12],width=.37,color=accent,label="Hires",zorder=3)
ax2.bar([i+.2 for i in x],[int(r["exits"]) for r in last12],width=.37,color=loss,label="Exits",zorder=3)
ax2.set_xticks(x[::2],labels[::2]); ax2.set_ylim(0, max(max(int(r["hires"]),int(r["exits"])) for r in last12)*1.3); ax2.legend(frameon=False,loc="upper left",fontsize=9,ncols=2)
ax2.set_title("Monthly hires vs. exits",loc="left",fontsize=16,color=ink,weight="semibold")
ax3.grid(False)
rates=[float(r["trailing_12m_exit_pct"]) for r in departments]
names=[r["department"] for r in departments]
bars=ax3.barh(names,rates,color=[accent]*(len(rates)-1)+[loss])
for i, val in enumerate(rates):
    near_company = abs(val-float(latest["trailing_12m_exit_pct"])) < max(rates)*.10
    ax3.text(val-.5 if near_company else val+.4, i, f"{val:.1f}%", ha="right" if near_company else "left",va="center",color="white" if near_company else ink,fontsize=12)
ax3.set_xlim(0,max(rates)*1.17)
ax3.xaxis.set_major_formatter(PercentFormatter(xmax=100,decimals=0))
ax3.axvline(float(latest["trailing_12m_exit_pct"]),color=muted,linestyle="--",linewidth=1.3,label="Company average")
ax3.legend(loc="lower right",frameon=False,fontsize=9)
ax3.set_title("Rolling 12-month exit rate by department",loc="left",fontsize=16,color=ink,weight="semibold")
fig.text(.045,.10, f"ONBOARDING: {cohort['early_exits']} of {cohort['eligible_hires']} fully observed hires left within 90 days ({float(cohort['exit_90d_pct']):.1f}%). Review hire-cohort retention.",fontsize=14,weight="semibold",color=ink)
fig.text(.045,.045,"Source: seeded synthetic employment episodes. Exit rate = annual exits / mean monthly average headcount. No real employee data.",color=muted,fontsize=10)
fig.savefig(ROOT / "reports/summary.png",dpi=180,facecolor=bg)
