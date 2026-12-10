import csv
from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


DATA = Path("data/crashes.parquet")
OUT = Path("out")
YEARS = list(range(2013, 2026))
SEASONS = ["Winter", "Spring", "Summer", "Fall"]
data_path = DATA.as_posix().replace("'", "''")

con = duckdb.connect()
con.execute(
    f"""
    CREATE VIEW crashes AS
    SELECT crash_date, number_of_persons_injured, number_of_persons_killed
    FROM read_parquet('{data_path}')
    """
)

season_expr = """
CASE
  WHEN EXTRACT(MONTH FROM crash_date) IN (12, 1, 2) THEN 'Winter'
  WHEN EXTRACT(MONTH FROM crash_date) IN (3, 4, 5) THEN 'Spring'
  WHEN EXTRACT(MONTH FROM crash_date) IN (6, 7, 8) THEN 'Summer'
  ELSE 'Fall'
END
"""
period_filter = "crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01'"

# Option 1: average count of crash rows in each season-year cell.
crash_by_year = con.execute(
    f"""
    SELECT EXTRACT(YEAR FROM crash_date)::INTEGER AS year,
           {season_expr} AS season,
           COUNT(*) AS crashes
    FROM crashes
    WHERE {period_filter}
    GROUP BY year, season
    """
).df()
crash_summary = (
    crash_by_year.groupby("season", as_index=False)["crashes"]
    .agg(total_crashes="sum", mean_crashes_per_year="mean")
)
crash_summary["complete_years"] = len(YEARS)
crash_summary["season_order"] = crash_summary["season"].map({s: i for i, s in enumerate(SEASONS)})
crash_summary = crash_summary.sort_values("season_order").drop(columns="season_order")
crash_summary.to_csv(OUT / "values_1.csv", index=False, float_format="%.6f")

# Option 2: average complete-case count of reported injured plus reported killed.
casualties_by_year = con.execute(
    f"""
    SELECT EXTRACT(YEAR FROM crash_date)::INTEGER AS year,
           {season_expr} AS season,
           SUM(number_of_persons_injured + number_of_persons_killed) AS reported_injured_plus_killed,
           COUNT(*) AS complete_outcome_crash_rows
    FROM crashes
    WHERE {period_filter}
      AND number_of_persons_injured IS NOT NULL
      AND number_of_persons_killed IS NOT NULL
    GROUP BY year, season
    """
).df()
casualty_summary = (
    casualties_by_year.groupby("season", as_index=False)
    .agg(
        total_reported_injured_plus_killed=("reported_injured_plus_killed", "sum"),
        mean_reported_injured_plus_killed_per_year=("reported_injured_plus_killed", "mean"),
        complete_outcome_crash_rows=("complete_outcome_crash_rows", "sum"),
    )
)
casualty_summary["complete_years"] = len(YEARS)
casualty_summary["season_order"] = casualty_summary["season"].map({s: i for i, s in enumerate(SEASONS)})
casualty_summary = casualty_summary.sort_values("season_order").drop(columns="season_order")
casualty_summary.to_csv(OUT / "values_2.csv", index=False, float_format="%.6f")


def plot_bars(df, value_column, title, ylabel, footnote, output):
    fig, ax = plt.subplots(figsize=(9, 5.5))
    x = range(len(df))
    bars = ax.bar(x, df[value_column], color=["#5B8DB8", "#70A87A", "#E59C45", "#8073AC"])
    ax.set_xticks(list(x), df["season"])
    ax.set_ylabel(ylabel)
    ax.set_title(title, fontsize=12, pad=14)
    ax.grid(axis="y", alpha=0.25)
    ax.set_axisbelow(True)
    ax.bar_label(bars, fmt="%.1f", padding=4, fontsize=9)
    fig.text(0.5, 0.025, footnote, ha="center", va="bottom", fontsize=8, wrap=True)
    fig.tight_layout(rect=(0, 0.08, 1, 1))
    fig.savefig(OUT / output, dpi=170, bbox_inches="tight")
    plt.close(fig)


plot_bars(
    crash_summary,
    "mean_crashes_per_year",
    "Mean police-reported motor vehicle crashes per year by season\nNYC crash rows dated 2013–2025 (13 complete calendar years)",
    "Mean crash rows per calendar year",
    "Limitation: crash counts are not risk per trip or mile; traffic/travel exposure is not in this dataset.",
    "option_1.png",
)
plot_bars(
    casualty_summary,
    "mean_reported_injured_plus_killed_per_year",
    "Mean reported people injured plus killed per year by season\nNYC crash rows dated 2013–2025 with both outcome fields reported",
    "Mean reported people injured + killed per calendar year",
    "Limitation: each reported person is counted equally; traffic/travel exposure is not in this dataset.",
    "option_2.png",
)

print("Option 1 values:\n", crash_summary.to_string(index=False))
print("Option 2 values:\n", casualty_summary.to_string(index=False))
