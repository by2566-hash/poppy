import datetime

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


YEARS = range(2013, 2026)
SOURCE = "data/crashes.parquet"

query = """
    SELECT
        year(crash_date) AS year,
        count(*) AS injured_crash_rows
    FROM read_parquet(?)
    WHERE crash_date >= ?
      AND crash_date < ?
      AND number_of_persons_injured >= 1
    GROUP BY year
    ORDER BY year
"""
values = duckdb.connect().execute(
    query,
    [SOURCE, datetime.date(2013, 1, 1), datetime.date(2026, 1, 1)],
).fetchdf()
values = (
    values.set_index("year")
    .reindex(YEARS, fill_value=0)
    .rename_axis("year")
    .reset_index()
)
values["year"] = values["year"].astype(int)
values["injured_crash_rows"] = values["injured_crash_rows"].astype(int)
values.to_csv("out/values_1.csv", index=False)

fig, ax = plt.subplots(figsize=(10, 5.8))
ax.plot(
    values["year"],
    values["injured_crash_rows"],
    color="#2369a8",
    marker="o",
    linewidth=2.2,
)
ax.set_title(
    "NYC Police-Reported Crashes with at Least One Person Injured\n"
    "Annual count of crash rows, 2013–2025",
    loc="left",
    fontsize=14,
    fontweight="bold",
    pad=15,
)
ax.text(
    0,
    1.01,
    "Excludes 18 rows with missing injury totals; absolute counts are not adjusted for annual crash volume.",
    transform=ax.transAxes,
    fontsize=9,
    color="#555555",
    va="bottom",
)
ax.set_xlabel("Calendar year of crash")
ax.set_ylabel("Crashes with ≥1 person injured (rows)")
ax.set_xticks(list(YEARS))
ax.tick_params(axis="x", rotation=45)
ax.grid(axis="y", color="#dddddd", linewidth=0.8)
ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout()
fig.savefig("out/option_1.png", dpi=180, bbox_inches="tight")
