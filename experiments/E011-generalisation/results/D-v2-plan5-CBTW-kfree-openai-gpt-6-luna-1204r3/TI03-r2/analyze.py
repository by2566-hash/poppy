from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


OUT = Path("out")
DATA = "data/crashes.parquet"
START = "2013-01-01"
END = "2026-01-01"

con = duckdb.connect()

# Final plan 1: all crash rows with dates in the specified years, grouped by year.
annual_crashes = con.execute(
    """
    SELECT year(crash_date) AS year, count(*) AS crash_rows
    FROM read_parquet(?)
    WHERE crash_date >= ?::DATE AND crash_date < ?::DATE
    GROUP BY year
    ORDER BY year
    """,
    [DATA, START, END],
).df()
annual_crashes.to_csv(OUT / "values_1.csv", index=False)

fig, ax = plt.subplots(figsize=(11, 5.8))
ax.bar(annual_crashes["year"], annual_crashes["crash_rows"], color="#3f78a8", width=0.76)
ax.set_title("Police-reported NYC motor vehicle crashes per year (2013–2025)", fontsize=14, pad=30)
ax.text(
    0.5,
    1.015,
    "Annual row count; context only—no weather conditions or traffic-exposure denominator",
    transform=ax.transAxes,
    ha="center",
    va="bottom",
    fontsize=9,
    color="#444444",
)
ax.set_xlabel("Calendar year of crash_date")
ax.set_ylabel("Police-reported crash rows")
ax.set_xticks(annual_crashes["year"])
ax.tick_params(axis="x", rotation=45)
ax.grid(axis="y", alpha=0.25)
fig.tight_layout()
fig.savefig(OUT / "option_1.png", dpi=170, bbox_inches="tight")
plt.close(fig)

# Final plan 2: only rows with both count fields known; injury/death is an
# event-level indicator and the denominator is eligible crash rows per year.
annual_severity = con.execute(
    """
    SELECT
      year(crash_date) AS year,
      count(*) AS eligible_crash_rows,
      sum(CASE WHEN number_of_persons_injured > 0 OR number_of_persons_killed > 0
               THEN 1 ELSE 0 END) AS injury_or_death_crash_rows
    FROM read_parquet(?)
    WHERE crash_date >= ?::DATE AND crash_date < ?::DATE
      AND number_of_persons_injured IS NOT NULL
      AND number_of_persons_killed IS NOT NULL
    GROUP BY year
    ORDER BY year
    """,
    [DATA, START, END],
).df()
annual_severity["share_injury_or_death_pct"] = (
    annual_severity["injury_or_death_crash_rows"] / annual_severity["eligible_crash_rows"] * 100
)
annual_severity.to_csv(OUT / "values_2.csv", index=False)

fig, ax = plt.subplots(figsize=(11, 5.8))
ax.plot(
    annual_severity["year"],
    annual_severity["share_injury_or_death_pct"],
    marker="o",
    linewidth=2,
    color="#bf5b35",
)
ax.set_title("Share of eligible NYC police-reported crashes with injury or death (2013–2025)", fontsize=14, pad=30)
ax.text(
    0.5,
    1.015,
    "Context only—not rainy-weather risk; excludes 42 rows missing an injury or death count",
    transform=ax.transAxes,
    ha="center",
    va="bottom",
    fontsize=9,
    color="#444444",
)
ax.set_xlabel("Calendar year of crash_date")
ax.set_ylabel("Crash rows with ≥1 person injured or killed (%)")
ax.set_xticks(annual_severity["year"])
ax.tick_params(axis="x", rotation=45)
ax.grid(alpha=0.25)
fig.tight_layout()
fig.savefig(OUT / "option_2.png", dpi=170, bbox_inches="tight")
plt.close(fig)

con.close()
