import csv
from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(__file__).resolve().parent.parent
OUT = Path(__file__).resolve().parent
PARQUET = ROOT / "data" / "crashes.parquet"
YEARS = list(range(2013, 2026))

con = duckdb.connect()
yearly = con.execute(
    """
    SELECT year(crash_date) AS year,
           count(*) AS all_nyc_crash_records,
           count(*) FILTER (WHERE lower(trim(borough)) = 'manhattan') AS manhattan_crash_records
    FROM read_parquet(?)
    WHERE crash_date IS NOT NULL
      AND year(crash_date) BETWEEN 2013 AND 2025
    GROUP BY year(crash_date)
    ORDER BY year
    """,
    [str(PARQUET)],
).fetchdf()

yearly = yearly.set_index("year").reindex(YEARS, fill_value=0).reset_index()
yearly["manhattan_share_percent"] = (
    yearly["manhattan_crash_records"] / yearly["all_nyc_crash_records"] * 100
)

with (OUT / "values_1.csv").open("w", newline="") as f:
    writer = csv.writer(f)
    writer.writerow(["year", "manhattan_crash_record_count"])
    writer.writerows(
        (int(row.year), int(row.manhattan_crash_records))
        for row in yearly.itertuples(index=False)
    )

with (OUT / "values_2.csv").open("w", newline="") as f:
    writer = csv.writer(f)
    writer.writerow([
        "year", "manhattan_crash_records", "all_nyc_crash_records", "manhattan_share_percent"
    ])
    writer.writerows(
        (
            int(row.year),
            int(row.manhattan_crash_records),
            int(row.all_nyc_crash_records),
            f"{row.manhattan_share_percent:.6f}",
        )
        for row in yearly.itertuples(index=False)
    )

def format_axis(ax):
    ax.axvline(2025, color="#777777", linestyle="--", linewidth=1.2)
    ax.text(2025.1, 0.97, "Pricing begins", transform=ax.get_xaxis_transform(),
            ha="left", va="top", fontsize=8, color="#555555")
    ax.set_xticks(YEARS)
    ax.set_xticklabels([str(year) for year in YEARS], rotation=45, ha="right")
    ax.grid(axis="y", color="#dddddd", linewidth=0.7)
    ax.spines[["top", "right"]].set_visible(False)


fig, ax = plt.subplots(figsize=(9, 5.3))
ax.plot(yearly["year"], yearly["manhattan_crash_records"], marker="o", color="#276FBF")
ax.set_title("Annual police-reported crash-record count\nManhattan borough, 2013–2025", loc="left", fontsize=14, weight="bold", pad=14)
fig.text(0.125, 0.91,
         "Crash-record counts are not toll-zone counts or per-vehicle risk; 2025 is the first pricing year.",
         ha="left", va="center", fontsize=9, color="#555555")
ax.set_ylabel("Crash records")
ax.set_xlabel("Crash year")
ax.set_ylim(bottom=0)
format_axis(ax)
fig.tight_layout(rect=(0, 0, 1, 0.87))
fig.savefig(OUT / "option_1.png", dpi=180, bbox_inches="tight")
plt.close(fig)

fig, ax = plt.subplots(figsize=(9, 5.3))
ax.plot(yearly["year"], yearly["manhattan_share_percent"], marker="o", color="#D17A22")
ax.set_title("Manhattan's share of NYC police-reported crash records\n2013–2025", loc="left", fontsize=14, weight="bold", pad=14)
fig.text(0.125, 0.91,
         "Denominator includes records with missing borough; this is not toll-zone or per-vehicle risk.",
         ha="left", va="center", fontsize=9, color="#555555")
ax.set_ylabel("Manhattan share of dated NYC crash records (%)")
ax.set_xlabel("Crash year")
ax.set_ylim(0, 25)
format_axis(ax)
fig.tight_layout(rect=(0, 0, 1, 0.87))
fig.savefig(OUT / "option_2.png", dpi=180, bbox_inches="tight")
plt.close(fig)
