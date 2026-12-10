import csv
from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "out"
PARQUET = ROOT / "data" / "crashes.parquet"
FACTOR = "Aggressive Driving/Road Rage"

con = duckdb.connect()
con.execute(f"CREATE VIEW crashes AS SELECT crash_date, contributing_factor_vehicle_1 FROM read_parquet('{PARQUET}')")

# The final plans use complete calendar years 2013-2025. Each record is one crash.
data = con.execute(
    """SELECT year(crash_date)::INTEGER AS year,
              count(*)::BIGINT AS all_crash_rows,
              count(*) FILTER (WHERE contributing_factor_vehicle_1 IS NOT NULL
                  AND trim(contributing_factor_vehicle_1) <> ''
                  AND lower(trim(contributing_factor_vehicle_1)) NOT IN
                      ('unknown', 'unspecified', 'not known', 'not reported', 'n/a', 'na', 'none', 'null', 'no contributing factor')
                  AND NOT regexp_matches(trim(contributing_factor_vehicle_1), '^[0-9]+$'))::BIGINT
                  AS usable_primary_factor_rows,
              count(*) FILTER (WHERE contributing_factor_vehicle_1 = 'Aggressive Driving/Road Rage')::BIGINT
                  AS road_rage_labeled_crash_rows
       FROM crashes
       WHERE year(crash_date) BETWEEN 2013 AND 2025
       GROUP BY 1 ORDER BY 1"""
).df()
data["share_of_usable_factor_crashes_percent"] = (
    100 * data["road_rage_labeled_crash_rows"] / data["usable_primary_factor_rows"]
)

count_values = data[["year", "road_rage_labeled_crash_rows", "all_crash_rows"]].rename(
    columns={"road_rage_labeled_crash_rows": "road_rage_labeled_crash_count"}
)
count_values.to_csv(OUT / "values_1.csv", index=False)

share_values = data[["year", "road_rage_labeled_crash_rows", "usable_primary_factor_rows", "share_of_usable_factor_crashes_percent"]].rename(
    columns={"road_rage_labeled_crash_rows": "road_rage_labeled_crash_count"}
)
share_values.to_csv(OUT / "values_2.csv", index=False)

plt.style.use("seaborn-v0_8-whitegrid")

fig, ax = plt.subplots(figsize=(10.5, 6.2))
ax.plot(data["year"], data["road_rage_labeled_crash_rows"], marker="o", linewidth=2.5, color="#b24a3a")
ax.set_title("Annual crashes with primary factor labeled Aggressive Driving/Road Rage\nNYC police-reported crashes, complete years 2013–2025", loc="left", fontsize=14, weight="bold", pad=16)
ax.set_xlabel("Crash year")
ax.set_ylabel("Crash records with exact primary-factor label")
ax.set_xticks(data["year"])
ax.tick_params(axis="x", rotation=45)
ax.text(0, -0.24, "Limitation: the field records one reported primary factor; 32.6% of 2013–2025 rows have NULL/Unspecified or numeric-only primary factors and cannot be identified by this label. 2012 is partial and excluded.", transform=ax.transAxes, fontsize=9, color="#444444", va="top", wrap=True)
fig.subplots_adjust(bottom=0.27, top=0.84, left=0.12, right=0.97)
fig.savefig(OUT / "option_1.png", dpi=180, bbox_inches="tight")
plt.close(fig)

fig, ax = plt.subplots(figsize=(10.5, 6.2))
ax.plot(data["year"], data["share_of_usable_factor_crashes_percent"], marker="o", linewidth=2.5, color="#315d87")
ax.set_title("Share of crashes with a usable primary factor labeled\nAggressive Driving/Road Rage, NYC, 2013–2025", loc="left", fontsize=14, weight="bold", pad=16)
ax.set_xlabel("Crash year")
ax.set_ylabel("Share of usable-primary-factor crash records (%)")
ax.set_xticks(data["year"])
ax.tick_params(axis="x", rotation=45)
ax.text(0, -0.24, "Denominator excludes NULL, blank, unknown-marker, Unspecified, and numeric-only primary factors; 32.6% of all 2013–2025 crash rows are excluded. 2012 is partial and excluded.", transform=ax.transAxes, fontsize=9, color="#444444", va="top", wrap=True)
fig.subplots_adjust(bottom=0.27, top=0.84, left=0.12, right=0.97)
fig.savefig(OUT / "option_2.png", dpi=180, bbox_inches="tight")
plt.close(fig)

print("Saved values_1.csv, values_2.csv, option_1.png, and option_2.png")
print(data.to_string(index=False))
