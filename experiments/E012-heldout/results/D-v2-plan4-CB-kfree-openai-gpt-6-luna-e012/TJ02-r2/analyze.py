import csv
from pathlib import Path

import duckdb
import matplotlib.pyplot as plt


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "out"
PARQUET = ROOT / "data" / "crashes.parquet"
YEARS = list(range(2013, 2026))
parquet_sql_path = str(PARQUET).replace("'", "''")
con = duckdb.connect()

# Final plan 1: one row per dated police-reported crash; count rows by calendar year.
crash_rows = con.execute(
    f"""
    SELECT year(crash_date) AS year, count(*) AS crash_rows
    FROM read_parquet('{parquet_sql_path}')
    WHERE crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01'
    GROUP BY year ORDER BY year
    """
).fetchall()
crash_map = {year: count for year, count in crash_rows}
with (OUT / "values_1.csv").open("w", newline="") as f:
    writer = csv.writer(f)
    writer.writerow(["year", "crash_rows"])
    writer.writerows((year, crash_map.get(year, 0)) for year in YEARS)

fig, ax = plt.subplots(figsize=(10, 5.8))
ax.bar(YEARS, [crash_map.get(year, 0) for year in YEARS], color="#2864a5", width=0.72)
ax.set_title("Annual count of police-reported NYC motor vehicle crashes\n2013–2025", fontsize=14, pad=15)
ax.set_xlabel("Calendar year of crash")
ax.set_ylabel("Crash records")
ax.set_xticks(YEARS)
ax.tick_params(axis="x", rotation=45)
ax.grid(axis="y", alpha=0.25)
fig.text(0.5, 0.015, "Limitation: crash counts do not measure dollar cost or severity; every plotted year has full calendar coverage.", ha="center", fontsize=9)
fig.tight_layout(rect=(0, 0.06, 1, 1))
fig.savefig(OUT / "option_1.png", dpi=180)
plt.close(fig)

# Final plan 2: mean reported persons injured plus killed per crash with both fields present.
casualty_rows = con.execute(
    f"""
    SELECT year(crash_date) AS year,
           count(*) AS eligible_crash_rows,
           avg(number_of_persons_injured + number_of_persons_killed)
             AS mean_injured_plus_killed_per_crash
    FROM read_parquet('{parquet_sql_path}')
    WHERE crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01'
      AND number_of_persons_injured IS NOT NULL
      AND number_of_persons_killed IS NOT NULL
    GROUP BY year ORDER BY year
    """
).fetchall()
casualty_map = {year: (eligible, mean_value) for year, eligible, mean_value in casualty_rows}
with (OUT / "values_2.csv").open("w", newline="") as f:
    writer = csv.writer(f)
    writer.writerow(["year", "eligible_crash_rows", "mean_injured_plus_killed_per_crash"])
    for year in YEARS:
        eligible, mean_value = casualty_map.get(year, (0, None))
        writer.writerow([year, eligible, f"{mean_value:.8f}" if mean_value is not None else ""])

fig, ax = plt.subplots(figsize=(10, 5.8))
ax.plot(
    YEARS,
    [casualty_map[year][1] for year in YEARS],
    color="#b24737",
    marker="o",
    linewidth=2.3,
)
ax.set_title("Mean persons injured plus killed per eligible NYC crash\n2013–2025", fontsize=14, pad=15)
ax.set_xlabel("Calendar year of crash")
ax.set_ylabel("People injured or killed per eligible crash")
ax.set_xticks(YEARS)
ax.tick_params(axis="x", rotation=45)
ax.grid(alpha=0.25)
fig.text(0.5, 0.015, "Limitation: human-harm intensity is not dollar cost; excludes 42 crashes with a missing person-count field.", ha="center", fontsize=9)
fig.tight_layout(rect=(0, 0.06, 1, 1))
fig.savefig(OUT / "option_2.png", dpi=180)
plt.close(fig)
