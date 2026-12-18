from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "out"
PARQUET = ROOT / "data" / "crashes.parquet"
FIRST_DAY = pd.Timestamp("2013-01-01")
LAST_DAY = pd.Timestamp("2025-12-31")
DAY_ORDER = ["Weekday", "Weekend"]

con = duckdb.connect()
data = con.execute(
    """
    SELECT CAST(crash_date AS DATE) AS crash_date,
           number_of_persons_killed
    FROM read_parquet(?)
    WHERE crash_date >= DATE '2013-01-01'
      AND crash_date < DATE '2026-01-01'
    """,
    [str(PARQUET)],
).df()
data["crash_date"] = pd.to_datetime(data["crash_date"])
data = data.dropna(subset=["number_of_persons_killed"]).copy()
data["day_type"] = data["crash_date"].dt.dayofweek.map(
    lambda day: "Weekend" if day >= 5 else "Weekday"
)
data["qualifies_as_fatal_crash"] = data["number_of_persons_killed"] > 0

calendar = pd.DataFrame({"date": pd.date_range(FIRST_DAY, LAST_DAY, freq="D")})
calendar["day_type"] = calendar["date"].dt.dayofweek.map(
    lambda day: "Weekend" if day >= 5 else "Weekday"
)
calendar_days = calendar.groupby("day_type").size().to_dict()
fatal_crashes = (
    data.loc[data["qualifies_as_fatal_crash"]]
    .groupby("day_type")
    .size()
    .reindex(DAY_ORDER, fill_value=0)
)
values = pd.DataFrame(
    {
        "day_type": DAY_ORDER,
        "fatal_crashes": [int(fatal_crashes[day]) for day in DAY_ORDER],
        "calendar_days": [int(calendar_days[day]) for day in DAY_ORDER],
    }
)
values["mean_fatal_crashes_per_calendar_day"] = (
    values["fatal_crashes"] / values["calendar_days"]
)
values.to_csv(OUT / "values_3.csv", index=False)

fig, ax = plt.subplots(figsize=(8, 5))
bars = ax.bar(
    values["day_type"],
    values["mean_fatal_crashes_per_calendar_day"],
    color=["#5277a3", "#df8e38"],
    width=0.62,
)
ax.bar_label(bars, fmt="%.3f", padding=4)
ax.set_ylabel("Mean fatal crashes per calendar day")
ax.set_title(
    "Mean daily count of crashes with ≥1 reported death\n"
    "NYC police-reported motor vehicle crashes, 2013–2025",
    pad=16,
)
ax.text(
    0.5,
    1.01,
    "Fatal-crash proxy only; serious nonfatal injuries and traffic exposure are unavailable",
    transform=ax.transAxes,
    ha="center",
    va="bottom",
    fontsize=9,
)
ax.spines[["top", "right"]].set_visible(False)
ax.set_ylim(0, max(values["mean_fatal_crashes_per_calendar_day"]) * 1.2)
fig.tight_layout()
fig.savefig(OUT / "option_3.png", dpi=180, bbox_inches="tight")
plt.close(fig)

print(values.to_string(index=False))
