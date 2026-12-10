import csv
from pathlib import Path

import duckdb
import matplotlib.pyplot as plt


ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "out"
PARQUET = ROOT / "data" / "crashes.parquet"
YEARS = list(range(2013, 2026))
quoted_path = str(PARQUET).replace("'", "''")
con = duckdb.connect()
con.execute(f"CREATE VIEW crashes AS SELECT * FROM read_parquet('{quoted_path}')")

crash_counts = con.execute(
    """
    SELECT year(crash_date) AS year, COUNT(*) AS crash_rows
    FROM crashes
    WHERE crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01'
    GROUP BY year ORDER BY year
    """
).fetchdf()
crash_counts.to_csv(OUT / "values_1.csv", index=False)

injury_rates = con.execute(
    """
    SELECT year(crash_date) AS year,
           COUNT(*) AS crashes_with_known_injury_count,
           SUM(number_of_persons_injured) AS persons_injured
    FROM crashes
    WHERE crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01'
      AND number_of_persons_injured IS NOT NULL
      AND number_of_persons_injured >= 0
    GROUP BY year ORDER BY year
    """
).fetchdf()
injury_rates["injuries_per_100_crashes"] = (
    injury_rates["persons_injured"] / injury_rates["crashes_with_known_injury_count"] * 100
)
injury_rates.to_csv(OUT / "values_2.csv", index=False)

plt.style.use("seaborn-v0_8-whitegrid")
fig, ax = plt.subplots(figsize=(11, 6))
ax.plot(crash_counts["year"], crash_counts["crash_rows"], marker="o", color="#245b8f", linewidth=2)
ax.set_title("Annual police-reported crash count in NYC, 2013–2025", fontsize=15, pad=28)
ax.text(0.5, 1.015, "All dated crash rows; weather and exposure are not recorded, so this is not a rain comparison.",
        transform=ax.transAxes, ha="center", va="bottom", fontsize=9, color="#555555")
ax.set_xlabel("Crash year")
ax.set_ylabel("Police-reported crash rows")
ax.set_xticks(YEARS)
ax.tick_params(axis="x", rotation=45)
fig.tight_layout()
fig.savefig(OUT / "option_1.png", dpi=180, bbox_inches="tight")
plt.close(fig)

fig, ax = plt.subplots(figsize=(11, 6))
ax.plot(injury_rates["year"], injury_rates["injuries_per_100_crashes"], marker="o", color="#a6542b", linewidth=2)
ax.set_title("Persons injured per 100 police-reported crashes in NYC, 2013–2025", fontsize=15, pad=28)
ax.text(0.5, 1.015, "Crashes with known, nonnegative injury counts; weather and exposure are not recorded.",
        transform=ax.transAxes, ha="center", va="bottom", fontsize=9, color="#555555")
ax.set_xlabel("Crash year")
ax.set_ylabel("Persons injured per 100 crashes")
ax.set_xticks(YEARS)
ax.tick_params(axis="x", rotation=45)
fig.tight_layout()
fig.savefig(OUT / "option_2.png", dpi=180, bbox_inches="tight")
plt.close(fig)

print("Wrote option_1.png, option_2.png, values_1.csv, values_2.csv")
