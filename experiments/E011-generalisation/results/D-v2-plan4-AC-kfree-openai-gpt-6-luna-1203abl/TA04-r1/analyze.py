import json
from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "out"
PARQUET = ROOT / "data" / "crashes.parquet"
FACTOR_FIELDS = [f"contributing_factor_vehicle_{i}" for i in range(1, 6)]
TARGET = "Driver Inattention/Distraction"
START_DATE = "2013-01-01"
END_DATE = "2025-12-31"

con = duckdb.connect()
parquet_literal = "'" + str(PARQUET).replace("'", "''") + "'"
con.execute(f"CREATE VIEW crashes AS SELECT * FROM read_parquet({parquet_literal})")
recorded_distraction = " OR ".join(
    f"coalesce(\"{field}\" = '{TARGET}', false)" for field in FACTOR_FIELDS
)
data = con.execute(
    f"""SELECT year(crash_date) AS year,
               count(*) AS all_crashes,
               sum(CASE WHEN {recorded_distraction} THEN 1 ELSE 0 END)::BIGINT
                   AS crashes_with_recorded_distraction
        FROM crashes
        WHERE crash_date BETWEEN DATE '{START_DATE}' AND DATE '{END_DATE}'
        GROUP BY year ORDER BY year"""
).df()
data["share_with_recorded_distraction"] = (
    data["crashes_with_recorded_distraction"] / data["all_crashes"]
)
data.to_csv(OUT / "values_1.csv", index=False)
data.to_csv(OUT / "values_2.csv", index=False)

years = data["year"].astype(int).tolist()
fig, ax = plt.subplots(figsize=(11, 6.2))
ax.plot(years, data["crashes_with_recorded_distraction"], marker="o", linewidth=2.2, color="#245a81")
ax.set_title(
    "Annual count of NYC police-reported crashes with recorded\n"
    "Driver Inattention/Distraction (complete years, 2013–2025)",
    fontsize=14,
    pad=18,
)
ax.set_xlabel("Crash year")
ax.set_ylabel("Crashes with exact factor label (count)")
ax.set_xticks(years)
ax.tick_params(axis="x", rotation=45)
ax.grid(axis="y", alpha=0.25)
fig.text(
    0.5,
    0.015,
    "Recorded-factor proxy only; missing/Unspecified factor entries are retained and may be unclassified.",
    ha="center",
    fontsize=9,
)
fig.tight_layout(rect=(0, 0.05, 1, 1))
fig.savefig(OUT / "option_1.png", dpi=180)
plt.close(fig)

fig, ax = plt.subplots(figsize=(11, 6.2))
ax.plot(years, data["share_with_recorded_distraction"] * 100, marker="o", linewidth=2.2, color="#ad5b35")
ax.set_title(
    "Share of NYC police-reported crashes with recorded\n"
    "Driver Inattention/Distraction (complete years, 2013–2025)",
    fontsize=14,
    pad=18,
)
ax.set_xlabel("Crash year")
ax.set_ylabel("Crashes with exact factor label (% of all crashes)")
ax.set_xticks(years)
ax.tick_params(axis="x", rotation=45)
ax.grid(axis="y", alpha=0.25)
fig.text(
    0.5,
    0.015,
    "Recorded-factor share, not distracted-driving prevalence; unclassified factor entries remain in denominator.",
    ha="center",
    fontsize=9,
)
fig.tight_layout(rect=(0, 0.05, 1, 1))
fig.savefig(OUT / "option_2.png", dpi=180)
plt.close(fig)
