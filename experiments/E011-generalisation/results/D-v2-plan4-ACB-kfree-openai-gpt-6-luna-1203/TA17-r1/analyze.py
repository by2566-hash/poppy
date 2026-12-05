from datetime import date
from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "out"
PARQUET = ROOT / "data" / "crashes.parquet"
YEARS = range(2013, 2026)
LOW, HIGH = min(YEARS), max(YEARS)
SEASON_YEAR = "CASE WHEN month(crash_date) = 1 AND day(crash_date) = 1 THEN year(crash_date) - 1 ELSE year(crash_date) END"
PERIOD = "CASE WHEN (month(crash_date) = 12 AND day(crash_date) >= 24) OR (month(crash_date) = 1 AND day(crash_date) = 1) THEN 'holiday' ELSE 'other_days' END"

con = duckdb.connect()
parquet_literal = str(PARQUET).replace("'", "''")
con.execute(f"CREATE VIEW crashes AS SELECT * FROM read_parquet('{parquet_literal}')")

# Option 1: combined recorded injuries and deaths per crash with complete fields.
severity = con.execute(
    f"""
    SELECT {SEASON_YEAR} AS season_year,
           {PERIOD} AS period,
           count(*) AS complete_outcome_crashes,
           sum(number_of_persons_injured) AS persons_injured,
           sum(number_of_persons_killed) AS persons_killed,
           sum(number_of_persons_injured + number_of_persons_killed) AS persons_harmed
    FROM crashes
    WHERE crash_date IS NOT NULL
      AND {SEASON_YEAR} BETWEEN {LOW} AND {HIGH}
      AND number_of_persons_injured IS NOT NULL
      AND number_of_persons_killed IS NOT NULL
    GROUP BY season_year, period
    ORDER BY season_year, period
    """
).df()
severity["persons_harmed_per_crash"] = severity["persons_harmed"] / severity["complete_outcome_crashes"]
severity.to_csv(OUT / "values_1.csv", index=False, float_format="%.6f")

fig, ax = plt.subplots(figsize=(11, 6.5))
for period, label, color in [
    ("holiday", "Dec 24–Jan 1 holiday window", "#b33a3a"),
    ("other_days", "Jan 2–Dec 23 other days", "#276678"),
]:
    part = severity[severity["period"] == period]
    ax.plot(part["season_year"], part["persons_harmed_per_crash"], marker="o", linewidth=2, label=label, color=color)
ax.set_title("Recorded persons injured or killed per crash with complete outcome fields\nNYC police-reported crashes, complete season years 2013–2025")
ax.set_xlabel("Season year (Jan 2–Jan 1)")
ax.set_ylabel("Injured + killed persons per crash")
ax.set_xticks(list(YEARS))
ax.grid(axis="y", alpha=0.25)
ax.legend(frameon=False)
fig.text(0.5, 0.015, "Limitation: recorded harm per crash, not risk per trip or vehicle-mile; traffic exposure is unavailable.", ha="center", fontsize=9)
fig.tight_layout(rect=(0, 0.05, 1, 1))
fig.savefig(OUT / "option_1.png", dpi=180)
plt.close(fig)

# Option 2: reported crash counts per calendar day in each period.
crashes = con.execute(
    f"""
    SELECT {SEASON_YEAR} AS season_year, {PERIOD} AS period, count(*) AS crash_rows
    FROM crashes
    WHERE crash_date IS NOT NULL
      AND {SEASON_YEAR} BETWEEN {LOW} AND {HIGH}
    GROUP BY season_year, period
    ORDER BY season_year, period
    """
).df()
day_counts = []
for year in YEARS:
    holiday_days = 9
    other_days = (date(year, 12, 24) - date(year, 1, 2)).days
    day_counts.extend([
        {"season_year": year, "period": "holiday", "calendar_days": holiday_days},
        {"season_year": year, "period": "other_days", "calendar_days": other_days},
    ])
crashes = crashes.merge(pd.DataFrame(day_counts), on=["season_year", "period"], how="left")
crashes["crashes_per_100_calendar_days"] = crashes["crash_rows"] / crashes["calendar_days"] * 100
crashes.to_csv(OUT / "values_2.csv", index=False, float_format="%.6f")

fig, ax = plt.subplots(figsize=(11, 6.5))
for period, label, color in [
    ("holiday", "Dec 24–Jan 1 holiday window", "#b33a3a"),
    ("other_days", "Jan 2–Dec 23 other days", "#276678"),
]:
    part = crashes[crashes["period"] == period]
    ax.plot(part["season_year"], part["crashes_per_100_calendar_days"], marker="o", linewidth=2, label=label, color=color)
ax.set_title("Police-reported crashes per 100 calendar days\nNYC crashes, complete season years 2013–2025")
ax.set_xlabel("Season year (Jan 2–Jan 1)")
ax.set_ylabel("Crashes per 100 calendar days")
ax.set_xticks(list(YEARS))
ax.grid(axis="y", alpha=0.25)
ax.legend(frameon=False)
fig.text(0.5, 0.015, "Limitation: calendar-day rate is not adjusted for travel volume or road-user exposure.", ha="center", fontsize=9)
fig.tight_layout(rect=(0, 0.05, 1, 1))
fig.savefig(OUT / "option_2.png", dpi=180)
plt.close(fig)
