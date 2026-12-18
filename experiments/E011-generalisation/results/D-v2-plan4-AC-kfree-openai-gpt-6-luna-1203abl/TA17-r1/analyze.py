from datetime import date
from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
OUT = Path(__file__).resolve().parent
PARQUET = (ROOT / "data" / "crashes.parquet").as_posix()
START = "2013-01-01"
END = "2025-12-31"
HOLIDAY_DATES = {"12-24", "12-25", "12-26", "12-27", "12-28", "12-29", "12-30", "12-31", "01-01"}
HOLIDAY_SQL = "strftime(crash_date, '%m-%d') IN (" + ",".join(f"'{d}'" for d in sorted(HOLIDAY_DATES)) + ")"

con = duckdb.connect()
daily = con.execute(
    f"""
    SELECT crash_date AS date, count(*)::BIGINT AS crashes
    FROM read_parquet('{PARQUET}')
    WHERE crash_date BETWEEN DATE '{START}' AND DATE '{END}'
    GROUP BY crash_date
    """
).df()
daily["date"] = pd.to_datetime(daily["date"])
calendar = pd.DataFrame({"date": pd.date_range(START, END, freq="D")})
calendar = calendar.merge(daily, on="date", how="left").fillna({"crashes": 0})
calendar["crashes"] = calendar["crashes"].astype("int64")
calendar["group"] = calendar["date"].dt.strftime("%m-%d").isin(HOLIDAY_DATES).map(
    {True: "Year-end holiday dates (Dec 24–Jan 1)", False: "All other dates"}
)
opt1 = (
    calendar.groupby("group", sort=False)
    .agg(numerator_crashes=("crashes", "sum"), denominator_calendar_days=("date", "size"))
    .reset_index()
)
opt1["metric_value"] = opt1["numerator_crashes"] / opt1["denominator_calendar_days"]
opt1.to_csv(OUT / "values_1.csv", index=False)

outcomes = con.execute(
    f"""
    WITH eligible AS (
      SELECT crash_date,
             number_of_persons_injured,
             number_of_persons_killed,
             ({HOLIDAY_SQL}) AS is_holiday,
             number_of_persons_injured + number_of_persons_killed AS casualties
      FROM read_parquet('{PARQUET}')
      WHERE crash_date BETWEEN DATE '{START}' AND DATE '{END}'
        AND number_of_persons_injured IS NOT NULL
        AND number_of_persons_killed IS NOT NULL
    )
    SELECT CASE WHEN is_holiday THEN 'Year-end holiday dates (Dec 24–Jan 1)'
                ELSE 'All other dates' END AS "group",
           count(*)::BIGINT AS denominator_crashes,
           sum(casualties)::BIGINT AS numerator_casualties,
           count(*) FILTER (WHERE casualties > 0)::BIGINT AS numerator_crashes_with_casualties
    FROM eligible
    GROUP BY is_holiday
    ORDER BY is_holiday DESC
    """
).df()
outcomes["mean_casualties_per_crash"] = outcomes["numerator_casualties"] / outcomes["denominator_crashes"]
outcomes["share_crashes_with_casualties"] = outcomes["numerator_crashes_with_casualties"] / outcomes["denominator_crashes"]
outcomes.to_csv(OUT / "values_2.csv", index=False)
outcomes.to_csv(OUT / "values_3.csv", index=False)

style = {"figure.figsize": (8, 5), "axes.spines.top": False, "axes.spines.right": False}
plt.rcParams.update(style)
colors = ["#c44e52", "#4c72b0"]

fig, ax = plt.subplots()
ax.bar(opt1["group"], opt1["metric_value"], color=colors)
ax.set_ylabel("Police-reported crashes per calendar day")
ax.set_title("Mean police-reported crashes per calendar day\nNYC crashes, complete years 2013–2025")
ax.tick_params(axis="x", rotation=12)
fig.text(0.5, 0.015, "Year-end window: Dec 24–Jan 1 inclusive; calendar days with zero crashes included. No travel-exposure denominator.", ha="center", fontsize=8)
fig.tight_layout(rect=(0, 0.06, 1, 1))
fig.savefig(OUT / "option_1.png", dpi=180)
plt.close(fig)

fig, ax = plt.subplots()
ax.bar(outcomes["group"], outcomes["mean_casualties_per_crash"], color=colors)
ax.set_ylabel("Reported persons injured or killed per crash")
ax.set_title("Mean reported injured-or-killed persons per crash\nNYC police-reported crashes, complete years 2013–2025")
ax.tick_params(axis="x", rotation=12)
fig.text(0.5, 0.015, "Year-end window: Dec 24–Jan 1 inclusive; excludes crashes missing either casualty count. No travel-exposure denominator.", ha="center", fontsize=8)
fig.tight_layout(rect=(0, 0.06, 1, 1))
fig.savefig(OUT / "option_2.png", dpi=180)
plt.close(fig)

fig, ax = plt.subplots()
ax.bar(outcomes["group"], outcomes["share_crashes_with_casualties"] * 100, color=colors)
ax.set_ylabel("Crashes with ≥1 reported person injured or killed (%)")
ax.set_title("Share of crashes involving a reported casualty\nNYC police-reported crashes, complete years 2013–2025")
ax.tick_params(axis="x", rotation=12)
fig.text(0.5, 0.015, "Year-end window: Dec 24–Jan 1 inclusive; excludes crashes missing either casualty count. No travel-exposure denominator.", ha="center", fontsize=8)
fig.tight_layout(rect=(0, 0.06, 1, 1))
fig.savefig(OUT / "option_3.png", dpi=180)
plt.close(fig)

print("Wrote values_1.csv, values_2.csv, values_3.csv and option_1.png, option_2.png, option_3.png")
