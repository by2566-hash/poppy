import csv
from pathlib import Path

import duckdb
import matplotlib.pyplot as plt


ROOT = Path(__file__).resolve().parent.parent
OUT = Path(__file__).resolve().parent
DATA = ROOT / "data" / "crashes.parquet"
YEARS = [2022, 2023, 2024, 2025]
LOCATION_FILTER = "upper(trim(borough)) = 'MANHATTAN' AND latitude >= 40.4 AND latitude < 40.768"


def write_csv(path, columns, rows):
    with path.open("w", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(columns)
        writer.writerows(rows)


con = duckdb.connect()
crash_counts = con.execute(
    f"""SELECT year(crash_date) AS year, count(*) AS crash_records
        FROM read_parquet(?)
        WHERE crash_date >= DATE '2022-01-01' AND crash_date < DATE '2026-01-01'
          AND {LOCATION_FILTER}
        GROUP BY year ORDER BY year""",
    [str(DATA)],
).fetchall()
if [row[0] for row in crash_counts] != YEARS:
    raise RuntimeError("Expected one annual value for every planned year")

write_csv(OUT / "values_1.csv", ["year", "crash_records"], crash_counts)

fig, ax = plt.subplots(figsize=(9, 5.4))
xs = [row[0] for row in crash_counts]
ys = [row[1] for row in crash_counts]
ax.plot(xs, ys, marker="o", linewidth=2.4, color="#245f8f")
for year, count in crash_counts:
    ax.annotate(f"{count:,}", (year, count), xytext=(0, 9), textcoords="offset points", ha="center", fontsize=9)
ax.set_xticks(YEARS)
ax.set_ylabel("Police-reported crash records")
ax.set_xlabel("Calendar year")
ax.set_ylim(bottom=0)
ax.set_title("Police-reported crash count per year\nManhattan toll-zone latitude proxy", loc="left", fontsize=14, weight="bold")
fig.text(0.125, 0.025, "Limit: approximate zone (Manhattan, 40.4° ≤ latitude < 40.768°); no vehicle-exposure denominator; descriptive, not causal.", fontsize=8.5)
ax.grid(axis="y", alpha=0.25)
fig.tight_layout(rect=(0, 0.07, 1, 1))
fig.savefig(OUT / "option_1.png", dpi=180, bbox_inches="tight")
plt.close(fig)

injury_shares = con.execute(
    f"""SELECT year(crash_date) AS year,
              count(*) AS denominator_crashes,
              count(*) FILTER (WHERE number_of_persons_injured > 0) AS injury_crashes
        FROM read_parquet(?)
        WHERE crash_date >= DATE '2022-01-01' AND crash_date < DATE '2026-01-01'
          AND {LOCATION_FILTER}
          AND number_of_persons_injured IS NOT NULL
          AND number_of_persons_injured >= 0
        GROUP BY year ORDER BY year""",
    [str(DATA)],
).fetchall()
if [row[0] for row in injury_shares] != YEARS:
    raise RuntimeError("Expected one annual value for every planned year")

values_2 = [
    (year, denominator, numerator, 100.0 * numerator / denominator)
    for year, denominator, numerator in injury_shares
]
write_csv(OUT / "values_2.csv", ["year", "denominator_crashes", "injury_crashes", "injury_crash_share_percent"], values_2)

fig, ax = plt.subplots(figsize=(9, 5.4))
xs = [row[0] for row in values_2]
ys = [row[3] for row in values_2]
ax.plot(xs, ys, marker="o", linewidth=2.4, color="#a24735")
for year, _, numerator, share in values_2:
    ax.annotate(f"{share:.2f}%\n({numerator:,} crashes)", (year, share), xytext=(0, 9), textcoords="offset points", ha="center", fontsize=8.5)
ax.set_xticks(YEARS)
ax.set_ylabel("Crashes with ≥1 reported person injured (%)")
ax.set_xlabel("Calendar year")
ax.set_ylim(min(ys) - 0.75, max(ys) + 1.1)
ax.set_title("Share of proxy-zone crashes with reported injuries\nManhattan toll-zone latitude proxy", loc="left", fontsize=14, weight="bold")
fig.text(0.125, 0.025, "Limit: injury involvement among reported crashes, not per-vehicle risk; approximate zone; descriptive, not causal.", fontsize=8.5)
ax.grid(axis="y", alpha=0.25)
fig.tight_layout(rect=(0, 0.07, 1, 1))
fig.savefig(OUT / "option_2.png", dpi=180, bbox_inches="tight")
plt.close(fig)

con.close()
