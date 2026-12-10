import csv
from pathlib import Path

import duckdb
import matplotlib.pyplot as plt


ROOT = Path(__file__).resolve().parents[1]
OUT = Path(__file__).resolve().parent
DATA = ROOT / "data" / "crashes.parquet"
YEARS = list(range(2013, 2026))

con = duckdb.connect()
data_literal = str(DATA).replace("'", "''")
con.execute(
    "CREATE VIEW crashes AS SELECT crash_date, number_of_persons_injured, number_of_persons_killed "
    f"FROM read_parquet('{data_literal}')"
)

# Framing 1: all dated crash rows, one row per reported crash.
crash_rows = con.execute(
    """SELECT year(crash_date) AS year, count(*) AS reported_crashes
       FROM crashes
       WHERE crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01'
       GROUP BY 1 ORDER BY 1"""
).fetchall()
crash_map = dict(crash_rows)
with (OUT / "values_1.csv").open("w", newline="") as f:
    writer = csv.writer(f)
    writer.writerow(["year", "reported_crashes"])
    writer.writerows((year, crash_map.get(year, 0)) for year in YEARS)

# Framing 2 and 3: complete records only; sum distinct injured and killed
# people, then derive the annual total and per-crash mean.
casualty_rows = con.execute(
    """SELECT year(crash_date) AS year,
              count(*) AS complete_crash_rows,
              sum(number_of_persons_injured) AS persons_injured,
              sum(number_of_persons_killed) AS persons_killed
       FROM crashes
       WHERE crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01'
         AND number_of_persons_injured IS NOT NULL
         AND number_of_persons_killed IS NOT NULL
       GROUP BY 1 ORDER BY 1"""
).fetchall()
casualty_map = {
    year: (complete_rows, int(injured or 0), int(killed or 0))
    for year, complete_rows, injured, killed in casualty_rows
}
eligible_rows = dict(con.execute(
    """SELECT year(crash_date), count(*) FROM crashes
       WHERE crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01'
       GROUP BY 1"""
).fetchall())

value_rows = []
for year in YEARS:
    complete, injured, killed = casualty_map.get(year, (0, 0, 0))
    total = injured + killed
    value_rows.append((year, eligible_rows.get(year, 0), complete,
                       eligible_rows.get(year, 0) - complete, injured, killed,
                       total, total / complete if complete else None))

with (OUT / "values_2.csv").open("w", newline="") as f:
    writer = csv.writer(f)
    writer.writerow(["year", "eligible_crash_rows", "complete_crash_rows", "excluded_missing_outcome_rows",
                     "persons_injured", "persons_killed", "total_persons_injured_or_killed"])
    writer.writerows(row[:7] for row in value_rows)

with (OUT / "values_3.csv").open("w", newline="") as f:
    writer = csv.writer(f)
    writer.writerow(["year", "eligible_crash_rows", "complete_crash_rows", "excluded_missing_outcome_rows",
                     "persons_injured", "persons_killed", "total_persons_injured_or_killed",
                     "persons_injured_or_killed_per_crash"])
    writer.writerows(value_rows)

plt.rcParams.update({"font.size": 10, "axes.titlesize": 14, "axes.labelsize": 11})

fig, ax = plt.subplots(figsize=(10, 5.6))
ax.plot(YEARS, [crash_map.get(year, 0) for year in YEARS], marker="o", color="#286090", linewidth=2.2)
ax.set_title("Police-reported motor vehicle crashes per year\nNew York City; all recorded crashes, 2013–2025")
ax.set_ylabel("Crash rows (one row per reported crash)")
ax.set_xlabel("Calendar year")
ax.set_xticks(YEARS)
ax.tick_params(axis="x", rotation=45)
ax.grid(axis="y", alpha=0.25)
fig.text(0.5, 0.01, "Limitation: crash counts are not dollar costs and do not measure cost per crash or inflation-adjusted expense.", ha="center", fontsize=9)
fig.tight_layout(rect=(0, 0.06, 1, 1))
fig.savefig(OUT / "option_1.png", dpi=180, bbox_inches="tight")
plt.close(fig)

fig, ax = plt.subplots(figsize=(10, 5.6))
totals = [casualty_map.get(year, (0, 0, 0))[1] + casualty_map.get(year, (0, 0, 0))[2] for year in YEARS]
ax.plot(YEARS, totals, marker="o", color="#b64b35", linewidth=2.2)
ax.set_title("People injured or killed in NYC motor vehicle crashes per year\nAll complete crash records, 2013–2025")
ax.set_ylabel("Reported people injured plus killed")
ax.set_xlabel("Calendar year")
ax.set_xticks(YEARS)
ax.tick_params(axis="x", rotation=45)
ax.grid(axis="y", alpha=0.25)
fig.text(0.5, 0.01, "Limitation: this is a count of people, not a dollar valuation or a measure of non-person costs.", ha="center", fontsize=9)
fig.tight_layout(rect=(0, 0.06, 1, 1))
fig.savefig(OUT / "option_2.png", dpi=180, bbox_inches="tight")
plt.close(fig)

fig, ax = plt.subplots(figsize=(10, 5.6))
means = [casualty_map.get(year, (0, 0, 0))[1] + casualty_map.get(year, (0, 0, 0))[2]
         for year in YEARS]
denominators = [casualty_map.get(year, (0, 0, 0))[0] for year in YEARS]
per_crash = [total / n if n else 0 for total, n in zip(means, denominators)]
ax.plot(YEARS, per_crash, marker="o", color="#468c63", linewidth=2.2)
ax.set_title("Average people injured or killed per NYC crash\nComplete crash records, 2013–2025")
ax.set_ylabel("Reported injured and killed people per crash")
ax.set_xlabel("Calendar year")
ax.set_xticks(YEARS)
ax.tick_params(axis="x", rotation=45)
ax.grid(axis="y", alpha=0.25)
fig.text(0.5, 0.01, "Limitation: an average human-harm count is not a dollar cost and excludes non-person costs.", ha="center", fontsize=9)
fig.tight_layout(rect=(0, 0.06, 1, 1))
fig.savefig(OUT / "option_3.png", dpi=180, bbox_inches="tight")
plt.close(fig)

print("Created option_1-3.png and values_1-3.csv")
