import csv
from pathlib import Path

import duckdb
import matplotlib.pyplot as plt


ROOT = Path(__file__).resolve().parent.parent
OUT = Path(__file__).resolve().parent
PARQUET = ROOT / "data" / "crashes.parquet"
VEHICLE_COLUMNS = [f"vehicle_type_code{i}" for i in range(1, 6)]
truck_expr = " OR ".join(
    f"upper(trim(coalesce({column}, ''))) LIKE '%TRUCK%'"
    for column in VEHICLE_COLUMNS
)
con = duckdb.connect()
con.execute(f"CREATE VIEW crashes AS SELECT * FROM read_parquet('{PARQUET.as_posix()}')")

# The final plans retain complete calendar years only and exclude unknown or
# impossible fatality counts from the eligible comparison population.
rows = con.execute(f"""
    SELECT year(crash_date)::INTEGER AS year,
           count(*)::BIGINT AS eligible_truck_crash_rows,
           count(*) FILTER (WHERE number_of_persons_killed >= 1)::BIGINT AS deadly_truck_crashes
    FROM crashes
    WHERE crash_date >= DATE '2013-01-01'
      AND crash_date < DATE '2026-01-01'
      AND ({truck_expr})
      AND number_of_persons_killed IS NOT NULL
      AND number_of_persons_killed >= 0
    GROUP BY year(crash_date)
    ORDER BY year
""").fetchall()

by_year = {year: (eligible, deadly) for year, eligible, deadly in rows}
years = list(range(2013, 2026))
records = []
for year in years:
    eligible, deadly = by_year.get(year, (0, 0))
    share = (100.0 * deadly / eligible) if eligible else None
    records.append({
        "year": year,
        "deadly_truck_crashes": deadly,
        "eligible_truck_crash_rows": eligible,
        "deadly_share_percent": round(share, 4) if share is not None else "",
    })

with (OUT / "values_1.csv").open("w", newline="") as stream:
    writer = csv.DictWriter(stream, fieldnames=["year", "deadly_truck_crashes", "eligible_truck_crash_rows"])
    writer.writeheader()
    for record in records:
        writer.writerow({key: record[key] for key in writer.fieldnames})
with (OUT / "values_2.csv").open("w", newline="") as stream:
    writer = csv.DictWriter(stream, fieldnames=["year", "deadly_truck_crashes", "eligible_truck_crash_rows", "deadly_share_percent"])
    writer.writeheader()
    for record in records:
        writer.writerow(record)

plt.style.use("seaborn-v0_8-whitegrid")

fig, ax = plt.subplots(figsize=(10, 5.8))
ax.plot(years, [r["deadly_truck_crashes"] for r in records], marker="o", linewidth=2.2, color="#b23a48")
ax.set_title("Annual count of fatal crashes involving a truck-coded vehicle\nNYC police-reported crashes, complete years 2013–2025", loc="left", fontsize=13, weight="bold")
ax.set_xlabel("Crash year")
ax.set_ylabel("Crashes with ≥1 person killed")
ax.set_xticks(years)
ax.tick_params(axis="x", rotation=45)
ax.text(0, -0.24, "Truck-coded = ‘TRUCK’ in any of five vehicle-type fields; excludes unknown fatality counts. Not exposure-adjusted; truck-coded crash denominator changes sharply in 2016.", transform=ax.transAxes, fontsize=8.5, va="top")
fig.tight_layout()
fig.savefig(OUT / "option_1.png", dpi=180, bbox_inches="tight")
plt.close(fig)

fig, ax = plt.subplots(figsize=(10, 5.8))
ax.plot(years, [r["deadly_share_percent"] for r in records], marker="o", linewidth=2.2, color="#28666e")
ax.set_title("Share of truck-coded crashes that were fatal\nNYC police-reported crashes, complete years 2013–2025", loc="left", fontsize=13, weight="bold")
ax.set_xlabel("Crash year")
ax.set_ylabel("Crashes with ≥1 person killed (% of eligible truck-coded crashes)")
ax.set_xticks(years)
ax.tick_params(axis="x", rotation=45)
ax.text(0, -0.24, "Fatal = ≥1 person killed; denominator excludes unknown fatality counts. Truck-coded = ‘TRUCK’ in any of five vehicle-type fields; not exposure-adjusted.", transform=ax.transAxes, fontsize=8.5, va="top")
fig.tight_layout()
fig.savefig(OUT / "option_2.png", dpi=180, bbox_inches="tight")
plt.close(fig)
