"""Render the report and poster development panels from saved results."""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter


HERE = Path(__file__).resolve().parent
INK, TEAL, RUST, GRID = "#173747", "#007769", "#a94d2f", "#d2dfe0"


def direction_counts():
    """Read the same four DG-1 cells as the archived overcaution figure."""
    table = HERE.parents[2] / "experiments/E011-generalisation/analysis/master_table.md"
    cells = {}
    headline_table = table.read_text().split("## A. Each arm on its own headline questions", 1)[1].split("\n## ", 1)[0]
    for line in headline_table.splitlines():
        if not line.startswith("|"):
            continue
        row = [cell.strip() for cell in line.strip("|").split("|")]
        if len(row) >= 8 and row[1].startswith("dev ("):
            cells[row[0], row[1].split(" · ")[0]] = row[7].split(" = ")[0]
    full = "dev (E011 run as held-out for v4 on 12-03)"
    ablation = "dev (ablation)"
    return [[cells["D v2", full], cells["v4", full]],
            [cells["v4", ablation], cells["v4 − conclusion guard (kept base)", ablation]]]


def rates(counts):
    pairs = [tuple(map(int, count.split("/"))) for count in counts]
    return [100 * k / n for k, n in pairs]


def percent_axis(ax, ticks):
    ax.set_yticks(ticks)
    ax.yaxis.set_major_formatter(PercentFormatter(100, decimals=0))
    ax.grid(axis="y", color=GRID, linewidth=.65)
    ax.set_axisbelow(True)
    for key in ("top", "left", "right"):
        ax.spines[key].set_visible(False)
    ax.spines["bottom"].set_color(GRID)
    ax.tick_params(length=0, pad=3)


def build_development_figures():
    design, ablation = direction_counts()
    out = HERE / "figures"
    style = {"font.family": "DejaVu Sans", "font.size": 9, "pdf.fonttype": 42,
             "text.color": INK, "axes.labelcolor": INK,
             "xtick.color": INK, "ytick.color": INK}

    with plt.rc_context(style):
        fig = plt.figure(figsize=(7.25, 1.98))
        left = fig.add_axes([.315, .18, .211, .59])
        right = fig.add_axes([.645, .27, .335, .54])
        # Two dates, each with its own PCF-core result; later rows add one component.
        history = [42, 22, 19, 36, 22, 11]
        pos = [0, 1, 2.65, 3.65, 4.65, 5.65]
        labels = ["ENUM", "PCF-core", "PCF-core", "+ partial-answer guard",
                  "+ pre-filter missingness check", "+ denominator-shift disclosure"]
        left.barh(pos, history, height=.52, color=[INK, TEAL, INK, TEAL, TEAL, TEAL])
        left.set(xlim=(0, 52), ylim=(6.28, -.62), yticks=pos, yticklabels=labels,
                 xticks=[0, 20, 40])
        left.xaxis.set_major_formatter(PercentFormatter(100, decimals=0))
        left.tick_params(length=0, labelsize=8)
        left.grid(axis="x", color=GRID, linewidth=.65)
        left.set_axisbelow(True)
        for spine in left.spines.values():
            spine.set_visible(False)
        fig.text(.012, .90, "Development set · silent-error rate", weight="bold", fontsize=10)
        fig.text(.60, .90, "Same-session ablation · direction given", weight="bold", fontsize=10)
        for y, value in zip(pos, history):
            left.text(value + 1.2, y, f"{value}%", va="center", fontsize=8)
        for y, date in [(0, "Nov 13"), (2.65, "Nov 19")]:
            left.text(-1.43, y, date, transform=left.get_yaxis_transform(),
                      va="center", fontsize=8, weight="bold")
        left.axhline(1.84, color=GRID, linewidth=.7)
        right.bar([0, 1], rates(ablation), width=.25, color=[RUST, TEAL])
        right.set(xlim=(-.47, 1.47), ylim=(0, 120), xticks=[0, 1],
                  xticklabels=["With partial-\nanswer guard", "Without partial-\nanswer guard"])
        percent_axis(right, [0, 50, 100])
        for x, (count, pct) in enumerate(zip(ablation, rates(ablation))):
            right.text(x, pct+4, count, ha="center", fontsize=9, weight="bold")
        right.text(.5, -.48, "Silent-error rate difference −4 [−27, +21] pp",
                   transform=right.transAxes, ha="center", va="top", fontsize=8)
        fig.savefig(out / "development.pdf", bbox_inches="tight", pad_inches=.04)
        plt.close(fig)

        # Print adaptation of docs/report/figs/fig2_overcaution_regression.png.
        fig, axes = plt.subplots(1, 2, figsize=(7.3, 1.85), sharey=True)
        fig.subplots_adjust(left=.07, right=.98, bottom=.20, top=.73, wspace=.19)
        panels = [(design, ["ENUM", "PCF-v4"], [TEAL, RUST],
                   "Generalisation set · development data", "21 questions · whole configurations"),
                  (ablation, ["With guard", "Without guard"], [RUST, TEAL],
                   "Same-session ablation", "PCF-v4 = PCF-base + partial-answer guard")]
        for ax, (counts, names, colors, title, subtitle) in zip(axes, panels):
            values = rates(counts)
            ax.bar([0, 1], values, width=.37, color=colors)
            ax.set(xticks=[0, 1], xticklabels=names, xlim=(-.55, 1.55), ylim=(0, 127))
            percent_axis(ax, [0, 50, 100])
            ax.tick_params(labelsize=10.5)
            ax.text(0, 1.23, title, transform=ax.transAxes, fontsize=10.5, weight="bold")
            ax.text(0, 1.045, subtitle, transform=ax.transAxes, fontsize=10.5)
            for x, (pct, count) in enumerate(zip(values, counts)):
                ax.text(x, pct+3.2, f"{pct:.0f}% ({count})", ha="center",
                        va="bottom", fontsize=10.5, weight="bold")
        fig.savefig(out / "direction_development.pdf", bbox_inches="tight", pad_inches=.04)
        plt.close(fig)


if __name__ == "__main__":
    build_development_figures()
