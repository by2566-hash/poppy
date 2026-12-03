from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


DATA = "data/crashes.parquet"
OUT = Path("out")
YEARS = list(range(2013, 2026))

con = duckdb.connect()
annual = con.execute(
    f"""
    SELECT EXTRACT(YEAR FROM crash_date)::INTEGER AS year,
           COUNT(*) AS eligible_crashes,
           COUNT(*) FILTER (WHERE number_of_persons_killed >= 1) AS fatal_crashes,
           SUM(number_of_persons_killed) AS persons_killed
    FROM read_parquet('{DATA}')
    WHERE crash_date >= DATE '2013-01-01'
      AND crash_date < DATE '2026-01-01'
      AND LOWER(TRIM(borough)) = 'manhattan'
      AND number_of_persons_killed IS NOT NULL
    GROUP BY year
    ORDER BY year
    """
).df()
annual = annual.set_index("year").reindex(YEARS, fill_value=0).rename_axis("year").reset_index()
annual["fatal_crash_share_percent"] = 100 * annual["fatal_crashes"] / annual["eligible_crashes"]
annual["persons_killed_per_1000_crashes"] = 1000 * annual["persons_killed"] / annual["eligible_crashes"]

limitation = (
    "Reported Manhattan crashes only; borough is missing/unknown for many records, "
    "6 Manhattan death counts are missing, and partial 2026 is excluded."
)

values_1 = annual[["year", "eligible_crashes", "fatal_crashes", "fatal_crash_share_percent"]]
values_1.to_csv(OUT / "values_1.csv", index=False, float_format="%.6f")
fig, ax = plt.subplots(figsize=(10, 5.8))
ax.plot(annual["year"], annual["fatal_crash_share_percent"], marker="o", linewidth=2.2, color="#b03a2e")
ax.set_title("Crashes with at least one reported death (%), Manhattan, 2013–2025\nReported police crash records; one record per crash", fontsize=14, pad=14)
ax.set_xlabel("Crash year")
ax.set_ylabel("Fatal crashes / eligible crashes (%)")
ax.set_xticks(YEARS)
ax.grid(axis="y", alpha=0.3)
ax.text(0.01, -0.22, limitation, transform=ax.transAxes, fontsize=8.5, wrap=True)
fig.tight_layout()
fig.savefig(OUT / "option_1.png", dpi=180, bbox_inches="tight")
plt.close(fig)

values_2 = annual[["year", "eligible_crashes", "persons_killed", "persons_killed_per_1000_crashes"]]
values_2.to_csv(OUT / "values_2.csv", index=False, float_format="%.6f")
fig, ax = plt.subplots(figsize=(10, 5.8))
ax.plot(annual["year"], annual["persons_killed_per_1000_crashes"], marker="o", linewidth=2.2, color="#21618c")
ax.set_title("Reported persons killed per 1,000 crashes, Manhattan, 2013–2025\nReported police crash records; one record per crash", fontsize=14, pad=14)
ax.set_xlabel("Crash year")
ax.set_ylabel("Persons killed / eligible crashes × 1,000")
ax.set_xticks(YEARS)
ax.grid(axis="y", alpha=0.3)
ax.text(0.01, -0.22, limitation, transform=ax.transAxes, fontsize=8.5, wrap=True)
fig.tight_layout()
fig.savefig(OUT / "option_2.png", dpi=180, bbox_inches="tight")
plt.close(fig)
