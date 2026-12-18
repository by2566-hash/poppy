import csv
from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "out"
parquet_path = str(ROOT / "data" / "crashes.parquet").replace("'", "''")
factors = [f"contributing_factor_vehicle_{i}" for i in range(1, 6)]
speed_match = " OR ".join(
    f"UPPER(TRIM(COALESCE({column}, ''))) = 'UNSAFE SPEED'" for column in factors
)

con = duckdb.connect()
query = f"""
    SELECT YEAR(crash_date) AS year,
           COUNT(*) AS all_crashes,
           COUNT(*) FILTER (WHERE {speed_match}) AS unsafe_speed_crashes
    FROM read_parquet('{parquet_path}')
    WHERE crash_date >= DATE '2013-01-01'
      AND crash_date < DATE '2026-01-01'
    GROUP BY YEAR(crash_date)
    ORDER BY year
"""
df = con.execute(query).df()
con.close()
df["share_percent"] = df["unsafe_speed_crashes"] / df["all_crashes"] * 100

df.to_csv(OUT / "values_1.csv", index=False, float_format="%.6f")
df.to_csv(OUT / "values_2.csv", index=False, float_format="%.6f")

harm_query = f"""
    SELECT YEAR(crash_date) AS year,
           COUNT(*) AS unsafe_speed_crashes,
           SUM(number_of_persons_injured) AS persons_injured,
           SUM(number_of_persons_killed) AS persons_killed,
           SUM(number_of_persons_injured + number_of_persons_killed) AS people_harmed
    FROM read_parquet('{parquet_path}')
    WHERE crash_date >= DATE '2013-01-01'
      AND crash_date < DATE '2026-01-01'
      AND ({speed_match})
      AND number_of_persons_injured IS NOT NULL
      AND number_of_persons_killed IS NOT NULL
    GROUP BY YEAR(crash_date)
    ORDER BY year
"""
con = duckdb.connect()
harm = con.execute(harm_query).df()
con.close()
harm.to_csv(OUT / "values_3.csv", index=False, float_format="%.6f")

fig, ax = plt.subplots(figsize=(10.5, 5.8))
ax.plot(df["year"], df["unsafe_speed_crashes"], color="#245b8f", marker="o", linewidth=2.4)
ax.set_title("Annual crashes with an explicitly reported Unsafe Speed factor\nNYC police-reported motor vehicle crashes, 2013–2025", fontsize=14, pad=16)
ax.set_xlabel("Crash year")
ax.set_ylabel("Crashes")
ax.set_xticks(df["year"])
ax.tick_params(axis="x", rotation=35)
ax.grid(axis="y", alpha=0.28)
fig.text(0.5, 0.015, "Only explicit Unsafe Speed entries in the five contributing-factor fields are counted; unknown/Unspecified entries are not treated as speed reports. Primary-factor missing/Unspecified records fall from 45.0% in 2015 to 28.0% in 2016; partial 2026 is excluded.", ha="center", fontsize=8.5, wrap=True)
fig.tight_layout(rect=(0, 0.07, 1, 1))
fig.savefig(OUT / "option_1.png", dpi=180, bbox_inches="tight")
plt.close(fig)

fig, ax = plt.subplots(figsize=(10.5, 5.8))
ax.plot(df["year"], df["share_percent"], color="#a34b2f", marker="o", linewidth=2.4)
ax.set_title("Share of crashes with an explicitly reported Unsafe Speed factor\nNYC police-reported motor vehicle crashes, 2013–2025", fontsize=14, pad=16)
ax.set_xlabel("Crash year")
ax.set_ylabel("Crashes with Unsafe Speed factor (% of all crashes)")
ax.set_xticks(df["year"])
ax.tick_params(axis="x", rotation=35)
ax.grid(axis="y", alpha=0.28)
fig.text(0.5, 0.015, "Denominator is all police-reported crashes in each year; unknown/Unspecified factors remain in it. Primary-factor missing/Unspecified falls from 45.0% in 2015 to 28.0% in 2016; not exposure-adjusted. Partial 2026 is excluded.", ha="center", fontsize=8.5, wrap=True)
fig.tight_layout(rect=(0, 0.07, 1, 1))
fig.savefig(OUT / "option_2.png", dpi=180, bbox_inches="tight")
plt.close(fig)

fig, ax = plt.subplots(figsize=(10.5, 5.8))
ax.plot(harm["year"], harm["people_harmed"], color="#6a4c93", marker="o", linewidth=2.4)
ax.set_title("People injured or killed in crashes reporting Unsafe Speed\nNYC police-reported motor vehicle crashes, 2013–2025", fontsize=14, pad=16)
ax.set_xlabel("Crash year")
ax.set_ylabel("Persons injured plus persons killed")
ax.set_xticks(harm["year"])
ax.tick_params(axis="x", rotation=35)
ax.grid(axis="y", alpha=0.28)
fig.text(0.5, 0.015, "These are all person injuries/deaths in crashes listing Unsafe Speed, not outcomes proven caused by speed. Reporting completeness changes materially around 2015–2016; partial 2026 is excluded.", ha="center", fontsize=8.5, wrap=True)
fig.tight_layout(rect=(0, 0.07, 1, 1))
fig.savefig(OUT / "option_3.png", dpi=180, bbox_inches="tight")
plt.close(fig)
