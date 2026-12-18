from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "out"
PARQUET = ROOT / "data" / "crashes.parquet"
VEHICLE_COLS = [f"vehicle_type_code{i}" for i in range(1, 6)]
TRUCK = " OR ".join(f"upper(trim(coalesce({c}, ''))) LIKE '%TRUCK%'" for c in VEHICLE_COLS)
con = duckdb.connect()
con.execute(f"CREATE VIEW crashes AS SELECT * FROM read_parquet('{PARQUET.as_posix()}')")

annual = con.execute(f"""
    WITH base AS (
        SELECT *, ({TRUCK}) AS truck_any
        FROM crashes
        WHERE crash_date IS NOT NULL
    )
    SELECT year(crash_date) AS year,
           count(*) AS all_dated_crash_rows,
           count(*) FILTER (WHERE truck_any) AS truck_involved_crash_rows,
           count(*) FILTER (WHERE truck_any AND number_of_persons_killed IS NULL) AS truck_missing_killed_rows,
           count(*) FILTER (WHERE truck_any AND number_of_persons_killed IS NOT NULL) AS truck_known_killed_rows,
           count(*) FILTER (WHERE truck_any AND number_of_persons_killed IS NOT NULL
                              AND number_of_persons_killed >= 1) AS fatal_truck_crash_rows
    FROM base
    GROUP BY year
    ORDER BY year
""").fetchdf()
coverage = con.execute("""
    SELECT year(crash_date) AS year, min(crash_date) AS first_date, max(crash_date) AS last_date
    FROM crashes WHERE crash_date IS NOT NULL GROUP BY year ORDER BY year
""").fetchdf()
annual = annual.merge(coverage, on="year", how="left")
annual["partial_year"] = (annual.first_date.dt.month != 1) | (annual.first_date.dt.day != 1) | (annual.last_date.dt.month != 12) | (annual.last_date.dt.day != 31)
annual["fatal_truck_crash_count"] = annual["fatal_truck_crash_rows"].astype("int64")
annual["fatal_share_pct"] = 100 * annual["fatal_truck_crash_rows"] / annual["truck_known_killed_rows"]

count_values = annual[["year", "fatal_truck_crash_count", "truck_involved_crash_rows", "all_dated_crash_rows", "truck_missing_killed_rows", "partial_year"]].copy()
count_values.to_csv(OUT / "values_1.csv", index=False)
share_values = annual[["year", "fatal_truck_crash_rows", "truck_known_killed_rows", "truck_involved_crash_rows", "truck_missing_killed_rows", "fatal_share_pct", "partial_year"]].copy()
share_values.to_csv(OUT / "values_2.csv", index=False)

plt.style.use("seaborn-v0_8-whitegrid")
fig, ax = plt.subplots(figsize=(12.5, 6.5))
bars = ax.bar(annual.year, annual.fatal_truck_crash_count, color="#356a8a", width=0.72)
for bar, partial in zip(bars, annual.partial_year):
    if partial:
        bar.set_hatch("//")
        bar.set_edgecolor("#18394d")
ax.set_title("Fatal crashes involving truck-labeled vehicles: annual count\nNYC police-reported motor vehicle crashes, 2012–2026", fontsize=15, pad=17)
ax.text(0.5, 1.005, "Fatal = ≥1 person killed with a known killed count; truck = ‘TRUCK’ in any of vehicle type codes 1–5", transform=ax.transAxes, ha="center", va="bottom", fontsize=9.5)
ax.set_xlabel("Crash year (hatched bars are partial years: 2012 Jul–Dec; 2026 Jan–Jun)")
ax.set_ylabel("Fatal crash rows")
ax.set_xticks(annual.year)
ax.tick_params(axis="x", rotation=45)
ax.text(0.01, -0.23, "Limitation: truck-code defaults changed sharply around 2015–2017; 2026 has 8,877 crashes with killed-count missing, so its fatal count uses known outcomes only.", transform=ax.transAxes, ha="left", va="top", fontsize=9, wrap=True)
fig.tight_layout(rect=(0, 0.06, 1, 0.96))
fig.savefig(OUT / "option_1.png", dpi=180, bbox_inches="tight")
plt.close(fig)

fig, ax = plt.subplots(figsize=(12.5, 6.5))
ax.plot(annual.year, annual.fatal_share_pct, marker="o", markersize=6, linewidth=2.2, color="#aa563e")
partial = annual[annual.partial_year]
ax.scatter(partial.year, partial.fatal_share_pct, s=105, facecolors="none", edgecolors="#18394d", linewidths=1.5, zorder=3)
ax.set_title("Fatal-crash share among truck-labeled crashes with known outcomes\nNYC police-reported motor vehicle crashes, 2012–2026", fontsize=15, pad=17)
ax.text(0.5, 1.005, "Fatal = ≥1 person killed; denominator = truck-labeled crashes with nonmissing number_of_persons_killed", transform=ax.transAxes, ha="center", va="bottom", fontsize=9.5)
ax.set_xlabel("Crash year (open circles are partial years: 2012 Jul–Dec; 2026 Jan–Jun)")
ax.set_ylabel("Fatal crashes / eligible truck-involved crashes (%)")
ax.set_xticks(annual.year)
ax.tick_params(axis="x", rotation=45)
ax.set_ylim(bottom=0)
ax.text(0.01, -0.23, "Limitation: truck-code defaults changed sharply around 2015–2017; in 2026, 358 of 3,394 truck-labeled crashes lack killed-count data and are excluded.", transform=ax.transAxes, ha="left", va="top", fontsize=9, wrap=True)
fig.tight_layout(rect=(0, 0.06, 1, 0.96))
fig.savefig(OUT / "option_2.png", dpi=180, bbox_inches="tight")
plt.close(fig)

print(annual[["year", "fatal_truck_crash_count", "truck_involved_crash_rows", "truck_known_killed_rows", "truck_missing_killed_rows", "fatal_share_pct", "partial_year"]].to_string(index=False))
