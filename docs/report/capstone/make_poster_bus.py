"""Typeset the archived bus series as a wide panel for the 36-inch poster."""
import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

here = Path(__file__).resolve().parent
saved = here.parents[2] / "experiments/E012-heldout/results"
with next(saved.glob("*CBTW*/TB01-r2/out/values_1.csv")).open() as stream:
    rows = list(csv.DictReader(stream))
years = [int(row["year"]) for row in rows]
plt.rcParams.update({"font.size": 11, "pdf.fonttype": 42})
fig, axes = plt.subplots(1, 2, figsize=(7.15, 1.42), layout="constrained")
for ax, column, title, ticks, labels, color in [
    (axes[0], "crashes_with_bus_label", "Bus-labelled crashes", [0, 4000, 8000],
     ["0", "4k", "8k"], "#173747"),
    (axes[1], "bus_share_of_known_type_crashes_percent", "Share of classifiable crashes",
     [0, 2, 4], ["0%", "2%", "4%"], "#007769"),
]:
    values = [float(row[column]) for row in rows]
    ax.plot(years, values, color=color, lw=2)
    ax.scatter([years[0], years[-1]], [values[0], values[-1]], color=color, s=15)
    ax.set(ylim=(0, max(ticks[-1], max(values)*1.12)), xticks=[2013,2019,2025],
           yticks=ticks, yticklabels=labels)
    ax.set_title(title, loc="left", fontsize=11.5, weight="bold", color="#173747")
    ax.grid(axis="y", color="#d2dfe0", lw=.6)
    ax.set_axisbelow(True)
    ax.tick_params(length=0, colors="#173747")
    for spine in ax.spines.values():
        spine.set_visible(False)
fig.savefig(here / "figures/poster_bus.pdf", bbox_inches="tight", pad_inches=.03)
