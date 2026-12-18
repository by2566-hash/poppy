"""Rebuild the vector figures from the archived experiments, from any directory."""
import csv
import json
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter
from make_development_figures import build_development_figures

here = Path(__file__).resolve().parent
experiments = here.parents[2] / "experiments"
out = here / "figures"
out.mkdir(exist_ok=True)
ink, teal, rust, grid = "#173747", "#007769", "#A94D2F", "#C9D6D6"
plt.rcParams.update({"font.family":"DejaVu Sans","font.size":10,"pdf.fonttype":42,
                     "axes.spines.top":False,"axes.spines.right":False,
                     "axes.edgecolor":grid,"axes.labelcolor":ink,
                     "xtick.color":ink,"ytick.color":ink,"text.color":ink})

def save(fig, name):
    fig.savefig(out / (name + ".pdf"), bbox_inches="tight", pad_inches=.06)
    plt.close(fig)

# Two interpretations from one saved response. Draw them on separate labelled axes.
case = next((experiments / "E012-heldout/results").glob("*CBTW*/TB01-r2/out/values_1.csv"))
with case.open() as stream:
    rows = list(csv.DictReader(stream))
years = [int(row["year"]) for row in rows]
fig, axes = plt.subplots(1,2,figsize=(6.5,2.05),layout="constrained")
for ax, field, name, color, ticks, labels in [
    (axes[0],"crashes_with_bus_label","Bus-labelled crashes",ink,[0,4000,8000],["0","4k","8k"]),
    (axes[1],"bus_share_of_known_type_crashes_percent","Share among classifiable crashes",teal,[0,2,4],["0%","2%","4%"])]:
    vals = [float(row[field]) for row in rows]
    ax.plot(years,vals,color=color,lw=2.4)
    ax.scatter([years[0],years[-1]],[vals[0],vals[-1]],color=color,s=17,zorder=3)
    ax.set(xlim=(2012.6,2025.5),ylim=(0,max(max(vals)*1.14,ticks[-1])),xticks=[2013,2019,2025],yticks=ticks,yticklabels=labels)
    ax.set_title(name,fontsize=10.7,loc="left",fontweight="bold")
    ax.grid(axis="y",color=grid,lw=.6)
    ax.set_axisbelow(True)
save(fig,"bus_example")

build_development_figures()

with (experiments/"E012-heldout/report.json").open() as file:
    report=json.load(file)
fig, ax = plt.subplots(figsize=(5.7,2.35),layout="constrained")
for y,(key,name) in enumerate(zip("CBA",["PCF-final","PCF-base","ENUM"])):
    rate=report["per_arm"][key]["silent_error"]
    lo,hi=rate["ci"];p=rate["p"];color=teal if key=="C" else ink
    ax.hlines(y,lo,hi,color=color,lw=2.8);ax.vlines([lo,hi],y-.065,y+.065,color=color,lw=1.5)
    ax.scatter(p,y,s=65,color=color,zorder=3)
    ax.text(1.02,y,f'{p:.0%}  ({rate["k"]}/{rate["n"]})',va="center",fontsize=11,weight="bold",color=color)
ax.set(ylim=(-.5,2.5),xlim=(0,1.31),yticks=[0,1,2],yticklabels=["PCF-final","PCF-base","ENUM"],xticks=[0,.25,.5,.75,1])
ax.xaxis.set_major_formatter(PercentFormatter(1,0))
ax.tick_params(axis="both",length=0)
ax.set_xlabel("Share of chart options with a silent error",fontsize=10)
ax.grid(axis="x",color=grid,lw=.6);ax.set_axisbelow(True)
ax.spines["left"].set_visible(False); ax.spines["bottom"].set_visible(False)
save(fig,"heldout")
