import csv
from pathlib import Path

import duckdb
import matplotlib.pyplot as plt


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "out"
DATA = ROOT / "data" / "crashes.parquet"
TOTAL = 2_132_218
ORDER = ["Bronx", "Brooklyn", "Manhattan", "Queens", "Staten Island", "Not recorded/other"]

con = duckdb.connect()
rows = con.execute(
    f"""SELECT
       CASE
         WHEN borough IS NULL OR trim(borough) = '' OR upper(trim(borough)) IN
           ('UNKNOWN', 'UNKN', 'NOT KNOWN', 'NOT SPECIFIED', 'UNSPECIFIED', 'N/A', 'NA', 'NONE', 'NULL')
           THEN 'Not recorded/other'
         WHEN upper(trim(borough)) = 'BRONX' THEN 'Bronx'
         WHEN upper(trim(borough)) = 'BROOKLYN' THEN 'Brooklyn'
         WHEN upper(trim(borough)) = 'MANHATTAN' THEN 'Manhattan'
         WHEN upper(trim(borough)) = 'QUEENS' THEN 'Queens'
         WHEN upper(trim(borough)) = 'STATEN ISLAND' THEN 'Staten Island'
         ELSE 'Not recorded/other'
       END AS borough_group,
       count(*)::BIGINT AS crashes
       FROM read_parquet('{DATA}')
       WHERE crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01'
       GROUP BY borough_group"""
).fetchall()

counts = dict(rows)
counts = {name: int(counts.get(name, 0)) for name in ORDER}
assert sum(counts.values()) == TOTAL

for option_id in (1, 2):
    values_path = OUT / f"values_{option_id}.csv"
    with values_path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        if option_id == 1:
            writer.writerow(["borough_group", "crash_rows"])
            writer.writerows((name, counts[name]) for name in ORDER)
        else:
            writer.writerow(["borough_group", "crash_rows", "share_of_all_crash_rows_pct"])
            writer.writerows((name, counts[name], counts[name] / TOTAL * 100) for name in ORDER)

    ordered = sorted(ORDER, key=lambda name: counts[name])
    vals = [counts[name] if option_id == 1 else counts[name] / TOTAL * 100 for name in ordered]
    labels = [name for name in ordered]
    color_by_name = {
        "Bronx": "#3b82f6", "Brooklyn": "#3b82f6", "Manhattan": "#3b82f6",
        "Queens": "#3b82f6", "Staten Island": "#3b82f6", "Not recorded/other": "#9ca3af"
    }
    colors = [color_by_name[name] for name in ordered]

    fig, ax = plt.subplots(figsize=(10, 5.8))
    bars = ax.barh(labels, vals, color=colors)
    ax.set_axisbelow(True)
    ax.xaxis.grid(True, color="#e5e7eb", linewidth=0.8)
    ax.spines[["top", "right", "left"]].set_visible(False)
    ax.spines["bottom"].set_color("#cbd5e1")
    ax.tick_params(axis="y", length=0, labelsize=10)
    ax.tick_params(axis="x", colors="#475569")
    ax.set_xlabel("Recorded crash rows" if option_id == 1 else "Share of all crash rows (%)", color="#334155")
    if option_id == 1:
        ax.set_title("Recorded crash count by borough group, NYC crashes, 2013–2025", loc="left", fontsize=14, weight="bold", pad=26)
        for bar, value in zip(bars, vals):
            ax.text(value + max(vals) * 0.012, bar.get_y() + bar.get_height() / 2, f"{int(value):,}", va="center", fontsize=9, color="#334155")
        ax.set_xlim(0, max(vals) * 1.14)
        note = "One row per police-reported crash; not a per-resident rate. Borough is missing on 30.9% of rows, retained as Not recorded/other."
    else:
        ax.set_title("Share of recorded crash rows by borough group, NYC crashes, 2013–2025", loc="left", fontsize=14, weight="bold", pad=26)
        for bar, value in zip(bars, vals):
            ax.text(value + max(vals) * 0.012, bar.get_y() + bar.get_height() / 2, f"{value:.1f}%", va="center", fontsize=9, color="#334155")
        ax.set_xlim(0, max(vals) * 1.14)
        note = "Denominator: all 2,132,218 crash rows, including missing boroughs. Not a per-resident rate; 30.9% have no borough."
    fig.text(0.125, 0.025, note, ha="left", va="bottom", fontsize=8.5, color="#64748b", wrap=True)
    fig.tight_layout(rect=(0, 0.07, 1, 1))
    fig.savefig(OUT / f"option_{option_id}.png", dpi=180, bbox_inches="tight", facecolor="white")
    plt.close(fig)
