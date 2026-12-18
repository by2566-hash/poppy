"""Draw the frozen E012 contrasts; no scoring or resampling is performed."""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

here = Path(__file__).resolve().parent
source = here.parents[2] / "experiments/E012-heldout/report.json"
with source.open() as stream:
    differences = json.load(stream)["diff"]

fig, ax = plt.subplots(figsize=(6.2, 1.65), layout="constrained")
plt.rcParams["pdf.fonttype"] = 42
ax.axvline(0, color="#4c6268", linewidth=1, linestyle="--")
for row, (key, label) in enumerate([
    ("C-B", "PCF-final − PCF-base"),
    ("C-A", "PCF-final − ENUM"),
    ("B-A", "PCF-base − ENUM"),
]):
    values = differences[f"{key}|silent-error"]
    estimate, low, high = [100 * values[field] for field in ("d", "lo", "hi")]
    color = "#007769" if key == "C-B" else "#173747"
    ax.hlines(row, low, high, color=color, linewidth=2.4)
    ax.vlines([low, high], row - .08, row + .08, color=color, linewidth=1)
    ax.scatter(estimate, row, color=color, s=35, zorder=3)
    numbers = f"{estimate:+.0f}  [{low:+.0f}, {high:+.0f}]".replace("-", "−")
    ax.text(26, row, numbers, va="center", fontsize=10, color=color)
    ax.text(-62, row, label, ha="right", va="center", fontsize=10)
ax.set(xlim=(-65, 59), ylim=(2.5, -.5), yticks=[], xticks=[-60,-40,-20,0,20],
       xlabel="Difference in silent-error rate (percentage points)")
ax.tick_params(axis="x", length=2, labelsize=9)
for spine in ax.spines.values():
    spine.set_visible(False)
fig.savefig(here/"figures/paired_differences.pdf", bbox_inches="tight", pad_inches=.04)
