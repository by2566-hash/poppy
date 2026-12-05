import csv
from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "out"
PARQUET = ROOT / "data" / "crashes.parquet"
VALID_BOROUGHS = {
    "BRONX": "Bronx",
    "BROOKLYN": "Brooklyn",
    "MANHATTAN": "Manhattan",
    "QUEENS": "Queens",
    "STATEN ISLAND": "Staten Island",
}
UNKNOWN_TOKENS = {"", "UNKNOWN", "UNSPECIFIED", "NOT REPORTED", "N/A", "NA", "NONE", "NULL"}
PLOT_ORDER = ["Unknown/invalid", "Bronx", "Brooklyn", "Manhattan", "Queens", "Staten Island"]

parquet_sql_path = str(PARQUET).replace("'", "''")
con = duckdb.connect()
crashes = con.execute(
    f"""
    SELECT borough
    FROM read_parquet('{parquet_sql_path}')
    WHERE crash_date >= DATE '2013-01-01'
      AND crash_date < DATE '2026-01-01'
    """
).df()

def borough_group(value):
    if pd.isna(value):
        return "Unknown/invalid"
    normalized = str(value).strip().upper()
    if normalized in VALID_BOROUGHS:
        return VALID_BOROUGHS[normalized]
    if normalized in UNKNOWN_TOKENS or normalized not in VALID_BOROUGHS:
        return "Unknown/invalid"
    return "Unknown/invalid"


crashes["borough_group"] = crashes["borough"].map(borough_group)
counts = crashes.groupby("borough_group").size().reindex(PLOT_ORDER, fill_value=0)
total_rows = int(counts.sum())
shares = counts / total_rows * 100

for framing_id, metric in ((1, "count"), (2, "share")):
    plotted = pd.DataFrame(
        {
            "borough_group": PLOT_ORDER,
            "crash_rows": [int(counts[group]) for group in PLOT_ORDER],
        }
    )
    plotted["share_of_all_crash_rows_pct"] = [float(shares[group]) for group in PLOT_ORDER]
    value_column = "crash_rows" if metric == "count" else "share_of_all_crash_rows_pct"
    plotted = plotted.sort_values(value_column, ascending=True, kind="stable")
    output_columns = ["borough_group", "crash_rows"]
    if metric == "share":
        output_columns.append("share_of_all_crash_rows_pct")
    plotted[output_columns].to_csv(OUT / f"values_{framing_id}.csv", index=False, float_format="%.6f")

    fig, ax = plt.subplots(figsize=(9, 5.5))
    labels = plotted["borough_group"].tolist()
    values = plotted[value_column].tolist()
    bars = ax.barh(labels, values, color=["#9a9a9a" if label == "Unknown/invalid" else "#2878a5" for label in labels])
    ax.bar_label(bars, labels=[f"{int(value):,}" if metric == "count" else f"{value:.1f}%" for value in values], padding=5, fontsize=9)
    ax.set_xlabel("Police-reported crashes (rows)" if metric == "count" else "Share of all police-reported crash rows (%)")
    ax.set_ylabel("")
    ax.set_title(
        "Police-reported crash rows by borough group, NYC, 2013–2025"
        if metric == "count"
        else "Share of police-reported crash rows by borough group, NYC, 2013–2025",
        loc="left",
        fontsize=13,
        weight="bold",
        pad=30,
    )
    ax.text(
        0,
        1.015,
        "One row per crash; all 2013–2025 calendar years. Not a per-resident rate; 659,713 NULL borough rows are shown as Unknown/invalid.",
        transform=ax.transAxes,
        fontsize=8.5,
        color="#444444",
        va="bottom",
    )
    ax.spines[["top", "right", "left"]].set_visible(False)
    ax.grid(axis="x", alpha=0.2)
    ax.set_axisbelow(True)
    ax.set_xlim(0, max(values) * 1.18 if values else 1)
    fig.tight_layout()
    fig.savefig(OUT / f"option_{framing_id}.png", dpi=180, bbox_inches="tight")
    plt.close(fig)

print("total_crash_rows", total_rows)
for group in PLOT_ORDER:
    print(group, int(counts[group]), f"{shares[group]:.6f}%")
