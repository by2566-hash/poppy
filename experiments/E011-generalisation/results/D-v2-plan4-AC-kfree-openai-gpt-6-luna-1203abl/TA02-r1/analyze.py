from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "out"
PARQUET = ROOT / "data" / "crashes.parquet"
YEARS = list(range(2013, 2026))
FIRST_DAY = pd.Timestamp("2013-01-01")
LAST_DAY = pd.Timestamp("2025-12-31")

con = duckdb.connect()
data = con.execute(
    """
    SELECT CAST(crash_date AS DATE) AS crash_date,
           number_of_persons_injured,
           number_of_persons_killed
    FROM read_parquet(?)
    WHERE crash_date >= DATE '2013-01-01'
      AND crash_date < DATE '2026-01-01'
    """,
    [str(PARQUET)],
).df()
data["crash_date"] = pd.to_datetime(data["crash_date"])
data = data.dropna(
    subset=["number_of_persons_injured", "number_of_persons_killed"]
).copy()
data["day_type"] = data["crash_date"].dt.dayofweek.map(
    lambda day: "Weekend" if day >= 5 else "Weekday"
)
data["qualifies_as_injury_or_fatality_crash"] = (
    (data["number_of_persons_injured"] > 0)
    | (data["number_of_persons_killed"] > 0)
)
data["reported_injured_or_killed_people"] = (
    data["number_of_persons_injured"] + data["number_of_persons_killed"]
)

calendar = pd.DataFrame(
    {"date": pd.date_range(FIRST_DAY, LAST_DAY, freq="D")}
)
calendar["day_type"] = calendar["date"].dt.dayofweek.map(
    lambda day: "Weekend" if day >= 5 else "Weekday"
)
day_denominators = calendar.groupby("day_type").size().to_dict()
day_order = ["Weekday", "Weekend"]

crash_counts = (
    data.loc[data["qualifies_as_injury_or_fatality_crash"]]
    .groupby("day_type")
    .size()
    .reindex(day_order, fill_value=0)
)
values_1 = pd.DataFrame(
    {
        "day_type": day_order,
        "qualifying_crashes": [int(crash_counts[day]) for day in day_order],
        "calendar_days": [int(day_denominators[day]) for day in day_order],
    }
)
values_1["mean_qualifying_crashes_per_calendar_day"] = (
    values_1["qualifying_crashes"] / values_1["calendar_days"]
)
values_1.to_csv(OUT / "values_1.csv", index=False)

fig, ax = plt.subplots(figsize=(8, 5))
bars = ax.bar(
    values_1["day_type"],
    values_1["mean_qualifying_crashes_per_calendar_day"],
    color=["#5277a3", "#df8e38"],
    width=0.62,
)
ax.bar_label(bars, fmt="%.2f", padding=4)
ax.set_ylabel("Mean qualifying crashes per calendar day")
ax.set_title(
    "Mean daily count of crashes with ≥1 reported injury or death\n"
    "NYC police-reported motor vehicle crashes, 2013–2025",
    pad=16,
)
ax.text(
    0.5,
    1.01,
    "Broad harm proxy; no injury severity or traffic-exposure adjustment",
    transform=ax.transAxes,
    ha="center",
    va="bottom",
    fontsize=9,
)
ax.spines[["top", "right"]].set_visible(False)
ax.set_ylim(0, max(values_1["mean_qualifying_crashes_per_calendar_day"]) * 1.16)
fig.tight_layout()
fig.savefig(OUT / "option_1.png", dpi=180, bbox_inches="tight")
plt.close(fig)

person_totals = (
    data.groupby("day_type")[["number_of_persons_injured", "number_of_persons_killed"]]
    .sum()
    .reindex(day_order, fill_value=0)
)
values_2 = pd.DataFrame(
    {
        "day_type": day_order,
        "reported_injured_people": [
            int(person_totals.loc[day, "number_of_persons_injured"])
            for day in day_order
        ],
        "reported_killed_people": [
            int(person_totals.loc[day, "number_of_persons_killed"])
            for day in day_order
        ],
        "calendar_days": [int(day_denominators[day]) for day in day_order],
    }
)
values_2["reported_injured_or_killed_people"] = (
    values_2["reported_injured_people"] + values_2["reported_killed_people"]
)
values_2["mean_reported_injured_or_killed_people_per_calendar_day"] = (
    values_2["reported_injured_or_killed_people"] / values_2["calendar_days"]
)
values_2.to_csv(OUT / "values_2.csv", index=False)

fig, ax = plt.subplots(figsize=(8, 5))
bars = ax.bar(
    values_2["day_type"],
    values_2["mean_reported_injured_or_killed_people_per_calendar_day"],
    color=["#5277a3", "#df8e38"],
    width=0.62,
)
ax.bar_label(bars, fmt="%.2f", padding=4)
ax.set_ylabel("Mean reported injured or killed people per calendar day")
ax.set_title(
    "Mean daily count of people reported injured or killed\n"
    "in NYC police-reported motor vehicle crashes, 2013–2025",
    pad=16,
)
ax.text(
    0.5,
    1.01,
    "Person counts do not measure injury severity; no traffic-exposure adjustment",
    transform=ax.transAxes,
    ha="center",
    va="bottom",
    fontsize=9,
)
ax.spines[["top", "right"]].set_visible(False)
ax.set_ylim(
    0,
    max(values_2["mean_reported_injured_or_killed_people_per_calendar_day"])
    * 1.16,
)
fig.tight_layout()
fig.savefig(OUT / "option_2.png", dpi=180, bbox_inches="tight")
plt.close(fig)

print(values_1.to_string(index=False))
print(values_2.to_string(index=False))
