import csv
from pathlib import Path

import duckdb
import matplotlib.pyplot as plt


DATA = Path("data/crashes.parquet")
OUT = Path("out")
VALUES = OUT / "values_1.csv"
CHART = OUT / "option_1.png"

con = duckdb.connect()
data_path = str(DATA).replace("'", "''")
rows = con.execute(
    f"""
    WITH population AS (
      SELECT CASE
               WHEN vehicle_type_code1 IS NULL OR trim(vehicle_type_code1) = '' THEN 'Unknown'
               ELSE trim(vehicle_type_code1)
             END AS vehicle_type
      FROM read_parquet('{data_path}')
      WHERE crash_date >= DATE '2013-01-01'
        AND crash_date < DATE '2026-01-01'
    ), counts AS (
      SELECT vehicle_type, COUNT(*)::BIGINT AS crash_rows
      FROM population
      GROUP BY vehicle_type
    )
    SELECT vehicle_type, crash_rows
    FROM counts
    ORDER BY crash_rows DESC, lower(vehicle_type) ASC, vehicle_type ASC
    LIMIT 10
    """
).fetchall()

OUT.mkdir(parents=True, exist_ok=True)
with VALUES.open("w", newline="", encoding="utf-8") as f:
    writer = csv.writer(f)
    writer.writerow(["vehicle_type_code1_normalized", "crash_rows"])
    writer.writerows(rows)

labels = [r[0] for r in rows]
counts = [r[1] for r in rows]
fig, ax = plt.subplots(figsize=(11, 6.5))
positions = list(range(len(rows)))
ax.barh(positions, counts, color="#2878B5")
ax.set_yticks(positions, labels)
ax.invert_yaxis()
ax.set_xlabel("Crash rows")
ax.set_ylabel("Trimmed vehicle_type_code1 value")
ax.set_title(
    "Ten most frequent recorded vehicle_type_code1 values\n"
    "NYC police-reported crash rows, 2013–2025",
    loc="left",
    pad=14,
    fontsize=14,
    fontweight="bold",
)
ax.xaxis.set_major_formatter(plt.FuncFormatter(lambda value, _: f"{int(value):,}"))
ax.grid(axis="x", color="#D9E0E6", linewidth=0.8)
ax.set_axisbelow(True)
for pos, count in zip(positions, counts):
    ax.text(count, pos, f" {count:,}", va="center", ha="left", fontsize=9)
fig.text(
    0.01,
    0.01,
    "Limitation: one vehicle_type_code1 field per crash row; recorded labels are not validated vehicle classes.",
    ha="left",
    fontsize=9,
    color="#444444",
)
fig.tight_layout(rect=(0, 0.04, 1, 1))
fig.savefig(CHART, dpi=180, bbox_inches="tight")
plt.close(fig)

print(f"Saved {len(rows)} plotted groups to {VALUES} and chart to {CHART}")
