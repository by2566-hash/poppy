"""Draw report figures from saved development summaries and the frozen human audit."""
from fractions import Fraction
from pathlib import Path
import re

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter

here = Path(__file__).resolve().parent
dev = here.parents[2] / "experiments/E011-generalisation"
out = here / "figures"
ink, teal, rust, grid = "#173747", "#007769", "#a1482e", "#d6e1e1"
plt.rcParams.update({"font.family":"DejaVu Sans", "font.size":9, "pdf.fonttype":42,
                     "axes.spines.top":False, "axes.spines.right":False,
                     "text.color":ink, "axes.labelcolor":ink, "axes.edgecolor":grid,
                     "xtick.color":ink, "ytick.color":ink})

def save(fig, filename):
    fig.savefig(out / filename, bbox_inches="tight", pad_inches=.07)
    plt.close(fig)

# Each pair uses its own round's denominator, in Table A of the saved summary.
table = (dev / "analysis/master_table.md").read_text().split("## A.",1)[1].split("## B.",1)[0]
pairs = {}
for line in table.splitlines():
    cells = [c.strip() for c in line.strip("|").split("|")]
    if len(cells) < 8:
        continue
    match = re.match(r"dev \(round ([234])\)",cells[1])
    if match:
        point = tuple(100 * float(Fraction(cells[i].split()[0])) for i in (3,6))
        pairs.setdefault(int(match[1]), []).append(point)

fig, axes = plt.subplots(1,3,figsize=(7.0,2.60),sharex=True,sharey=True)
fig.subplots_adjust(left=.105,right=.96,bottom=.23,top=.82,wspace=.20)
names = {2:("PCF-base","First disclosure\n(shorter period)"), 3:("PCF-base","PCF-final"),
         4:("PCF-final","Required field")}
for ax, round_id in zip(axes,(2,3,4)):
    start, end = pairs[round_id]
    ax.set_title(f"Round {round_id}", loc="left", fontweight="bold")
    ax.set(xlim=(0,100),ylim=(0,108),xticks=[0,50,100],yticks=[0,50,100])
    ax.grid(color=grid,linewidth=.6); ax.set_axisbelow(True)
    ax.tick_params(length=0,pad=3,labelsize=8)
    ax.xaxis.set_major_formatter(PercentFormatter(100,decimals=0))
    ax.yaxis.set_major_formatter(PercentFormatter(100,decimals=0))
    ax.annotate("",xy=end,xytext=start,arrowprops={"arrowstyle":"->","color":"#82989b","lw":1.5,"shrinkA":4,"shrinkB":4})
    for index, ((x,y),label) in enumerate(zip((start,end),names[round_id])):
        color = ink if index==0 else (rust if round_id==2 else teal)
        ax.scatter(x,y,s=32,color=color,zorder=3)
        dx, dy, align = {
            (2,0):(-14,-6,"right"),(2,1):(0,-17,"center"),
            (3,0):(-1,-13,"right"),(3,1):(-3,-13,"center"),
            (4,0):(4,5,"left"),(4,1):(-5,-12,"left")
        }[round_id,index]
        ax.annotate(label,xy=(x,y),xytext=(dx,dy),textcoords="offset points",ha=align,
                    fontsize=8,color=color)
axes[0].set_ylabel("Direction over the\nrequested years")
fig.text(.52,.035,"Silent-error rate",ha="center")
save(fig,"direction_tradeoff.pdf")

text = (dev / "localise/split.txt").read_text().split("Recording change (",1)[1].split("TR01:",1)[0]
counts = dict(re.findall(r"^\s+(L1a|L1b|L1c|L3)\s+(\d+)",text,re.M))
fig, ax = plt.subplots(figsize=(6.0,1.55), layout="constrained")
labels = {"L1a": "Issue never surfaced", "L1b": "Finding omitted from conclusion",
          "L1c": "Partial disclosure", "L3": "Rubric grader error"}
for i, code in enumerate(labels):
    value=int(counts[code])
    ax.barh(i,value,color=rust if code=="L3" else teal,height=.59)
    ax.text(value+1.5,i,str(value),va="center",weight="bold")
ax.set(yticks=range(4),yticklabels=list(labels.values()),
       xlim=(0,85),xticks=[0,20,40,60,80],xlabel="Recording-change checks initially judged to fail")
ax.invert_yaxis(); ax.grid(axis="x",color=grid,linewidth=.6);ax.set_axisbelow(True);ax.tick_params(length=0)
save(fig,"miss_localisation.pdf")

audit=(dev/"m2-human-check/validate_output.txt").read_text()
def agreement(set_id, description):
    section=audit.split(f"\n{set_id} ",1)[1].split("->",1)[0]
    return int(re.search(description+r".*?(\d+)/10",section)[1])
adjudication=sum(agreement(s,"re-judge vs human") for s in ("S1","S2"))
grader=sum(agreement(s,r"g8\.3 vs human") for s in ("S1","S2"))
false_pass=[int(re.search(r"loosening: "+g+r".*?(\d+)/13",audit)[1]) for g in (r"g8\.4",r"g8\.3")]
fig, axes=plt.subplots(1,2,figsize=(6.65,1.80))
fig.subplots_adjust(left=.035,right=.965,bottom=.28,top=.76,wspace=.34)
for ax,n,vals,labels,title in [
    (axes[0],20,[adjudication,grader],["Blind adjudication","Rubric grader"],"Agreement with the human"),
    (axes[1],13,false_pass,["Three-pass ensemble","Rubric grader"],"Human-rated failures passed"),
]:
    ax.set_title(title,loc="left",weight="bold",fontsize=11)
    ax.set(ylim=(0,n*1.32),xlim=(-.6,1.6),xticks=[0,1],xticklabels=labels,yticks=[])
    ax.spines["left"].set_visible(False);ax.tick_params(length=0,labelsize=8.5)
    for i,val in enumerate(vals):
        ax.bar(i,val,color=([teal,ink] if n==20 else [rust,ink])[i],width=.42)
        ax.text(i,val+.5,f"{val}/{n}",ha="center",va="bottom",weight="bold")
save(fig,"human_audit.pdf")
