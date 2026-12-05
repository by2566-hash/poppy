import calendar

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


con = duckdb.connect()
con.execute(
    """
    CREATE VIEW crashes AS
    SELECT crash_date, number_of_persons_injured, number_of_persons_killed
    FROM read_parquet('data/crashes.parquet')
    WHERE crash_date >= DATE '2013-01-01'
      AND crash_date < DATE '2026-01-01'
    """
)

period_expr = """CASE
    WHEN (EXTRACT(month FROM crash_date) = 12 AND EXTRACT(day FROM crash_date) >= 24)
      OR (EXTRACT(month FROM crash_date) = 1 AND EXTRACT(day FROM crash_date) = 1)
    THEN 'Year-end window (Dec 24-Jan 1)'
    ELSE 'Other dates'
END"""

# Framing 1: report frequency per calendar-day exposure, not per-trip risk.
crashes = con.execute(
    f"""
    SELECT EXTRACT(year FROM crash_date)::INTEGER AS year,
           {period_expr} AS period,
           COUNT(*) AS crash_rows
    FROM crashes
    GROUP BY year, period
    ORDER BY year, period
    """
).df()
crashes["calendar_days"] = crashes.apply(
    lambda r: 9 if r["period"].startswith("Year-end") else (366 if calendar.isleap(int(r["year"])) else 365) - 9,
    axis=1,
)
crashes["crashes_per_calendar_day"] = crashes["crash_rows"] / crashes["calendar_days"]
crashes.to_csv("out/values_1.csv", index=False)

fig, ax = plt.subplots(figsize=(10.5, 5.8))
for period, group in crashes.groupby("period", sort=False):
    group = group.sort_values("year")
    ax.plot(group["year"], group["crashes_per_calendar_day"], marker="o", linewidth=2, label=period)
ax.set_title("Police-reported crashes per calendar day — NYC, 2013-2025", pad=14)
ax.set_xlabel("Calendar year (complete years 2013-2025)")
ax.set_ylabel("Crash rows per calendar day")
ax.grid(axis="y", alpha=0.25)
ax.legend(frameon=False)
fig.text(
    0.5,
    0.015,
    "Year-end window = Dec 24-Jan 1; dates are a proxy and crash frequency is not per-trip risk.",
    ha="center",
    fontsize=9,
)
fig.tight_layout(rect=[0, 0.06, 1, 0.94])
fig.savefig("out/option_1.png", dpi=180, bbox_inches="tight")
plt.close(fig)

# Framing 2: mean recorded persons injured or killed per crash with both fields present.
harm = con.execute(
    f"""
    SELECT EXTRACT(year FROM crash_date)::INTEGER AS year,
           {period_expr} AS period,
           COUNT(*) AS complete_outcome_crashes,
           SUM(number_of_persons_injured) AS persons_injured,
           SUM(number_of_persons_killed) AS persons_killed
    FROM crashes
    WHERE number_of_persons_injured IS NOT NULL
      AND number_of_persons_killed IS NOT NULL
    GROUP BY year, period
    ORDER BY year, period
    """
).df()
harm["persons_harmed"] = harm["persons_injured"] + harm["persons_killed"]
harm["persons_harmed_per_crash"] = harm["persons_harmed"] / harm["complete_outcome_crashes"]
harm.to_csv("out/values_2.csv", index=False)

fig, ax = plt.subplots(figsize=(10.5, 5.8))
for period, group in harm.groupby("period", sort=False):
    group = group.sort_values("year")
    ax.plot(group["year"], group["persons_harmed_per_crash"], marker="o", linewidth=2, label=period)
ax.set_title("Persons injured or killed per complete-outcome crash — NYC, 2013-2025", pad=14)
ax.set_xlabel("Calendar year (complete years 2013-2025)")
ax.set_ylabel("Persons injured + killed per crash")
ax.grid(axis="y", alpha=0.25)
ax.legend(frameon=False)
fig.text(
    0.5,
    0.015,
    "Dec 24-Jan 1 proxy; excludes 42 crashes missing either person outcome field; not per-trip risk.",
    ha="center",
    fontsize=9,
)
fig.tight_layout(rect=[0, 0.06, 1, 0.94])
fig.savefig("out/option_2.png", dpi=180, bbox_inches="tight")
plt.close(fig)
