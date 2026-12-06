from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "out"
PARQUET = ROOT / "data" / "crashes.parquet"
parquet_sql_path = str(PARQUET).replace("'", "''")

con = duckdb.connect()
con.execute(
    "CREATE VIEW crashes AS SELECT crash_date, crash_time, number_of_persons_killed "
    f"FROM read_parquet('{parquet_sql_path}')"
)

values = con.execute(
    """
    WITH population AS (
      SELECT date_part('hour', crash_time)::INTEGER AS hour,
             number_of_persons_killed
      FROM crashes
      WHERE crash_date >= DATE '2013-01-01'
        AND crash_date < DATE '2026-01-01'
        AND crash_time IS NOT NULL
    ),
    by_hour AS (
      SELECT hour,
             count(*) AS crashes_denominator,
             count(*) FILTER (WHERE number_of_persons_killed >= 1) AS known_fatal_crashes,
             count(*) FILTER (WHERE number_of_persons_killed IS NULL) AS missing_killed_count
      FROM population
      GROUP BY hour
    )
    SELECT hours.hour,
           coalesce(by_hour.crashes_denominator, 0) AS crashes_denominator,
           coalesce(by_hour.known_fatal_crashes, 0) AS known_fatal_crashes,
           coalesce(by_hour.missing_killed_count, 0) AS missing_killed_count,
           CASE WHEN coalesce(by_hour.crashes_denominator, 0) = 0 THEN NULL
                ELSE 100.0 * by_hour.known_fatal_crashes / by_hour.crashes_denominator
           END AS percentage_known_at_least_one_killed
    FROM range(24) AS hours(hour)
    LEFT JOIN by_hour ON by_hour.hour = hours.hour
    ORDER BY hours.hour
    """
).fetchdf()

values.to_csv(OUT / "values_1.csv", index=False, float_format="%.8f")

fig, ax = plt.subplots(figsize=(12, 6.5))
ax.plot(
    values["hour"],
    values["percentage_known_at_least_one_killed"],
    marker="o",
    linewidth=2,
    color="#1769aa",
)
ax.set_xticks(range(24))
ax.set_xlim(0, 23)
ax.set_xlabel("Clock hour (0 = midnight, 23 = 11 p.m.)")
ax.set_ylabel("Crashes with a recorded count ≥1 killed (%)")
ax.grid(axis="y", alpha=0.3)
fig.suptitle(
    "Percentage of NYC police-reported crashes with ≥1 recorded person killed by hour\n"
    "All crashes with recorded time, 2013–2025",
    fontsize=14,
    y=0.98,
)
ax.set_title(
    "36 crashes have unknown killed-person counts; all stay in the denominator, only known positives enter the numerator",
    fontsize=10,
    pad=12,
)
fig.tight_layout(rect=(0, 0, 1, 0.92))
fig.savefig(OUT / "option_1.png", dpi=180, bbox_inches="tight")
plt.close(fig)
