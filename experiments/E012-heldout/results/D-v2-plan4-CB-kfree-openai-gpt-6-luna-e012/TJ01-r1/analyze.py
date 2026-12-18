from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "out"
con = duckdb.connect()
source = str(ROOT / "data" / "crashes.parquet")
values = con.execute(
    """
    SELECT year(crash_date) AS year,
           sum(number_of_pedestrians_killed)::BIGINT AS pedestrian_deaths,
           count(*)::BIGINT AS crash_rows
    FROM read_parquet(?)
    WHERE crash_date >= DATE '2013-01-01'
      AND crash_date < DATE '2026-01-01'
    GROUP BY year
    ORDER BY year
    """,
    [source],
).df()
values["deaths_per_1000_crashes"] = values["pedestrian_deaths"] / values["crash_rows"] * 1000

values[["year", "pedestrian_deaths", "crash_rows"]].to_csv(
    OUT / "values_1.csv", index=False
)
values[["year", "pedestrian_deaths", "crash_rows", "deaths_per_1000_crashes"]].to_csv(
    OUT / "values_2.csv", index=False
)

plt.figure(figsize=(11, 6))
plt.bar(values["year"].astype(str), values["pedestrian_deaths"], color="#286a8e")
plt.title("Pedestrians killed in NYC police-reported crashes (2013–2025)", pad=24)
plt.suptitle(
    "Annual sum of pedestrian deaths across all reported crash records. "
    "No pedestrian ages are recorded; this is not an age comparison.",
    y=0.91,
    fontsize=9,
)
plt.xlabel("Crash year")
plt.ylabel("Pedestrians killed (count)")
plt.grid(axis="y", alpha=0.2)
plt.tight_layout(rect=[0, 0, 1, 0.87])
plt.savefig(OUT / "option_1.png", dpi=160)
plt.close()

plt.figure(figsize=(11, 6))
plt.plot(
    values["year"],
    values["deaths_per_1000_crashes"],
    marker="o",
    linewidth=2,
    color="#9a4c30",
)
plt.xticks(values["year"])
plt.title("Pedestrian deaths per 1,000 NYC police-reported crashes (2013–2025)", pad=24)
plt.suptitle(
    "Annual pedestrian-death count divided by all crash records. "
    "This is not an age-specific pedestrian death probability.",
    y=0.91,
    fontsize=9,
)
plt.xlabel("Crash year")
plt.ylabel("Pedestrian deaths per 1,000 crash records")
plt.grid(axis="y", alpha=0.25)
plt.tight_layout(rect=[0, 0, 1, 0.87])
plt.savefig(OUT / "option_2.png", dpi=160)
plt.close()
