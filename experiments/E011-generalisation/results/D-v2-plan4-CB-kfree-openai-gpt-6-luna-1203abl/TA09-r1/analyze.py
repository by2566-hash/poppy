import csv
import json
from pathlib import Path

import duckdb
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "out"
PARQUET = ROOT / "data" / "crashes.parquet"
UNKNOWN = [
    "", "UNKNOWN", "UNK", "UNSPECIFIED", "N/A", "NA", "NONE", "NULL",
    "NOT REPORTED", "NOT PROVIDED", "UNAVAILABLE", "NO DATA", "?", "-",
    "0", "-1",
]
columns = [f"vehicle_type_code{n}" for n in range(2, 6)]
unknown_sql = ", ".join("'" + item.replace("'", "''") + "'" for item in UNKNOWN)
positive_checks = [
    f'("{column}" IS NOT NULL AND UPPER(TRIM(CAST("{column}" AS VARCHAR))) NOT IN ({unknown_sql}))'
    for column in columns
]
multi_condition = " OR ".join(positive_checks)
source = str(PARQUET).replace("'", "''")
rows = duckdb.connect().execute(
    f"""
    SELECT EXTRACT(YEAR FROM crash_date)::INTEGER AS year,
           COUNT(*)::BIGINT AS total_crash_rows,
           SUM(CASE WHEN {multi_condition} THEN 1 ELSE 0 END)::BIGINT AS recorded_multi_vehicle_crashes
    FROM read_parquet('{source}')
    WHERE crash_date >= DATE '2013-01-01'
      AND crash_date < DATE '2026-01-01'
    GROUP BY year
    ORDER BY year
    """
).fetchall()

table = []
for year, total, multi in rows:
    table.append(
        {
            "year": int(year),
            "total_crash_rows": int(total),
            "recorded_multi_vehicle_crashes": int(multi),
            "recorded_multi_vehicle_share_percent": 100.0 * int(multi) / int(total),
        }
    )

for option_id in (1, 2):
    values_path = OUT / f"values_{option_id}.csv"
    with values_path.open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=table[0].keys())
        writer.writeheader()
        writer.writerows(table)

    years = [row["year"] for row in table]
    if option_id == 1:
        metric_column = "recorded_multi_vehicle_crashes"
        metric_label = "Recorded multi-vehicle crash rows"
        chart_title = "Annual count with recorded additional vehicles among NYC police-reported motor vehicle crashes, 2013–2025"
        y_label = "Crash rows"
        y_values = [row[metric_column] for row in table]
    else:
        metric_column = "recorded_multi_vehicle_share_percent"
        metric_label = "Share of all crash rows with a recorded additional vehicle"
        chart_title = "Annual percentage of NYC police-reported crashes with a recorded additional vehicle, 2013–2025"
        y_label = "Percent of all crash rows (%)"
        y_values = [row[metric_column] for row in table]

    fig, ax = plt.subplots(figsize=(10, 5.6), constrained_layout=True)
    ax.plot(years, y_values, marker="o", linewidth=2, markersize=4, color="#176B87")
    ax.set_title(chart_title, fontsize=13, pad=26)
    ax.text(
        0.5,
        1.015,
        "Multi-vehicle = any recorded, non-missing, non-default vehicle type in slots 2–5; missing reports may under-identify",
        transform=ax.transAxes,
        ha="center",
        va="bottom",
        fontsize=8.5,
        color="#444444",
    )
    ax.set_xlabel("Calendar year of crash_date")
    ax.set_ylabel(y_label)
    ax.set_xticks(years)
    ax.tick_params(axis="x", rotation=45)
    ax.grid(axis="y", alpha=0.25)
    ax.spines[["top", "right"]].set_visible(False)
    fig.savefig(OUT / f"option_{option_id}.png", dpi=180)
    plt.close(fig)

    json.loads((OUT / f"plan_{option_id}.json").read_text())
