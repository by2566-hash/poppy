from datetime import date, timedelta
from pathlib import Path
import csv

import duckdb
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

DATA = "data/crashes.parquet"
OUT = Path("out")
YEARS = range(2013, 2026)
YEAR_FILTER = "year(crash_date) BETWEEN 2013 AND 2025"

con = duckdb.connect()
con.execute(f"CREATE VIEW crashes AS SELECT * FROM read_parquet('{DATA}')")

# Denominators are actual calendar-hour opportunities in each included full year,
# counted by calendar day (Saturday/Sunday versus Monday-Friday) and clock hour.
calendar_days = []
for year in YEARS:
    day = date(year, 1, 1)
    while day.year == year:
        calendar_days.append((day, "Weekend" if day.weekday() >= 5 else "Weekday"))
        day += timedelta(days=1)
calendar_denoms = {
    status: sum(1 for _, day_status in calendar_days if day_status == status)
    for status in ("Weekday", "Weekend")
}
hours = pd.DataFrame(
    [(status, hour, calendar_denoms[status])
     for status in ("Weekday", "Weekend") for hour in range(24)],
    columns=["weekend_status", "hour", "calendar_hour_occurrences"],
)
hours["hour_label"] = hours["hour"].map(lambda h: f"{h:02d}:00")

# Option 1: all crashes with known pedestrian injury/death counts; zero-casualty
# crashes contribute zero to the casualty total.
burden = con.execute(
    f"""SELECT CASE WHEN dayofweek(crash_date) IN (0, 6) THEN 'Weekend' ELSE 'Weekday' END AS weekend_status,
              hour(crash_time) AS hour,
              sum(number_of_pedestrians_injured)::BIGINT AS pedestrians_injured,
              sum(number_of_pedestrians_killed)::BIGINT AS pedestrians_killed
       FROM crashes
       WHERE {YEAR_FILTER} AND crash_date IS NOT NULL AND crash_time IS NOT NULL
         AND number_of_pedestrians_injured IS NOT NULL AND number_of_pedestrians_killed IS NOT NULL
       GROUP BY 1, 2"""
).df()
burden["total_pedestrian_casualties"] = burden["pedestrians_injured"] + burden["pedestrians_killed"]
values1 = hours.merge(burden, on=["weekend_status", "hour"], how="left").fillna(
    {"pedestrians_injured": 0, "pedestrians_killed": 0, "total_pedestrian_casualties": 0}
)
values1["pedestrians_per_1000_calendar_hour_occurrences"] = (
    values1["total_pedestrian_casualties"] / values1["calendar_hour_occurrences"] * 1000
)
values1.insert(0, "years", "2013-2025")
values1["late_night_hour"] = values1["hour"].isin([22, 23, 0, 1, 2, 3, 4])
values1 = values1[[
    "years", "weekend_status", "hour", "hour_label", "late_night_hour",
    "pedestrians_injured", "pedestrians_killed", "total_pedestrian_casualties",
    "calendar_hour_occurrences", "pedestrians_per_1000_calendar_hour_occurrences",
]]
values1.to_csv(OUT / "values_1.csv", index=False, float_format="%.6f")

# Option 2: conditional fatality share among crashes with one or more reported
# pedestrian injuries/deaths; numerator is casualty crashes with a pedestrian death.
severity = con.execute(
    f"""SELECT CASE WHEN dayofweek(crash_date) IN (0, 6) THEN 'Weekend' ELSE 'Weekday' END AS weekend_status,
              hour(crash_time) AS hour,
              count(*)::BIGINT AS pedestrian_casualty_crashes,
              count(*) FILTER (WHERE number_of_pedestrians_killed > 0)::BIGINT AS crashes_with_pedestrian_death
       FROM crashes
       WHERE {YEAR_FILTER} AND crash_date IS NOT NULL AND crash_time IS NOT NULL
         AND number_of_pedestrians_injured IS NOT NULL AND number_of_pedestrians_killed IS NOT NULL
         AND number_of_pedestrians_injured >= 0 AND number_of_pedestrians_killed >= 0
         AND (number_of_pedestrians_injured > 0 OR number_of_pedestrians_killed > 0)
       GROUP BY 1, 2"""
).df()
values2 = hours[["weekend_status", "hour", "hour_label"]].merge(
    severity, on=["weekend_status", "hour"], how="left"
).fillna({"pedestrian_casualty_crashes": 0, "crashes_with_pedestrian_death": 0})
values2["pedestrian_death_crash_share_percent"] = np.where(
    values2["pedestrian_casualty_crashes"] > 0,
    100 * values2["crashes_with_pedestrian_death"] / values2["pedestrian_casualty_crashes"],
    np.nan,
)
values2.insert(0, "years", "2013-2025")
values2["late_night_hour"] = values2["hour"].isin([22, 23, 0, 1, 2, 3, 4])
values2 = values2[[
    "years", "weekend_status", "hour", "hour_label", "late_night_hour",
    "crashes_with_pedestrian_death", "pedestrian_casualty_crashes",
    "pedestrian_death_crash_share_percent",
]]
values2.to_csv(OUT / "values_2.csv", index=False, float_format="%.6f")

plt.rcParams.update({"font.size": 10, "axes.titleweight": "bold"})
colors = {"Weekday": "#2166ac", "Weekend": "#d6604d"}
labels = {"Weekday": "Weekdays (Mon-Fri)", "Weekend": "Weekend (Sat-Sun)"}
late_hours = [22, 23, 0, 1, 2, 3, 4]
x = np.arange(24)

fig, ax = plt.subplots(figsize=(12, 6.5))
ax.axvspan(-0.5, 4.5, color="#f4d35e", alpha=0.12, zorder=0)
ax.axvspan(21.5, 23.5, color="#f4d35e", alpha=0.12, zorder=0)
for status in ("Weekday", "Weekend"):
    part = values1[values1.weekend_status == status].sort_values("hour")
    ax.plot(x, part.pedestrians_per_1000_calendar_hour_occurrences, marker="o",
            linewidth=2.2, markersize=4, color=colors[status], label=labels[status])
ax.set_xticks(x, [f"{hour:02d}" for hour in x])
ax.set_xlabel("Crash clock hour (00:00-23:00); shaded = late night (22:00-04:59)")
ax.set_ylabel("Pedestrians injured or killed per 1,000 calendar-hour occurrences")
ax.set_title("Pedestrians injured or killed per 1,000 calendar-hour occurrences\nNYC police-reported crashes by hour and weekend status, 2013-2025")
ax.legend(frameon=False, ncol=2, loc="upper left")
ax.grid(axis="y", alpha=0.25)
fig.text(0.01, 0.012,
         "Reported crash burden, not risk per pedestrian: pedestrian exposure is unavailable. "
         "00:00 times are retained but may include default-coded unknown times.",
         ha="left", va="bottom", fontsize=9, color="#444444")
fig.tight_layout(rect=(0, 0.06, 1, 1))
fig.savefig(OUT / "option_1.png", dpi=180, bbox_inches="tight")
plt.close(fig)

fig, ax = plt.subplots(figsize=(12, 6.5))
ax.axvspan(-0.5, 4.5, color="#f4d35e", alpha=0.12, zorder=0)
ax.axvspan(21.5, 23.5, color="#f4d35e", alpha=0.12, zorder=0)
for status in ("Weekday", "Weekend"):
    part = values2[values2.weekend_status == status].sort_values("hour")
    ax.plot(x, part.pedestrian_death_crash_share_percent, marker="o",
            linewidth=2.2, markersize=4, color=colors[status], label=labels[status])
ax.set_xticks(x, [f"{hour:02d}" for hour in x])
ax.set_xlabel("Crash clock hour (00:00-23:00); shaded = late night (22:00-04:59)")
ax.set_ylabel("Casualty crashes with a pedestrian death (%)")
ax.set_title("Share of pedestrian-casualty crashes with a pedestrian death\nNYC police-reported crashes with pedestrian casualties, by hour/weekend, 2013-2025")
ax.legend(frameon=False, ncol=2, loc="upper left")
ax.grid(axis="y", alpha=0.25)
fig.text(0.01, 0.012,
         "Conditional on a reported crash with a pedestrian injured or killed; not exposure-adjusted risk. "
         "00:00 times are retained but may include default-coded unknown times.",
         ha="left", va="bottom", fontsize=9, color="#444444")
fig.tight_layout(rect=(0, 0.06, 1, 1))
fig.savefig(OUT / "option_2.png", dpi=180, bbox_inches="tight")
plt.close(fig)

def rate_per_hour(data, numerator, denominator):
    selected = data[data.hour.isin(late_hours)]
    return selected[numerator].sum() / selected[denominator].sum()

summary = []
for status in ("Weekday", "Weekend"):
    v1 = values1[values1.weekend_status == status]
    v1_late = v1[v1.hour.isin(late_hours)]
    v1_other = v1[~v1.hour.isin(late_hours)]
    v2 = values2[values2.weekend_status == status]
    v2_late = v2[v2.hour.isin(late_hours)]
    v2_other = v2[~v2.hour.isin(late_hours)]
    summary.append((
        status,
        v1_late.total_pedestrian_casualties.sum() / v1_late.calendar_hour_occurrences.sum() * 1000,
        v1_other.total_pedestrian_casualties.sum() / v1_other.calendar_hour_occurrences.sum() * 1000,
        v2_late.crashes_with_pedestrian_death.sum() / v2_late.pedestrian_casualty_crashes.sum() * 100,
        v2_other.crashes_with_pedestrian_death.sum() / v2_other.pedestrian_casualty_crashes.sum() * 100,
    ))
print("weekend_status,late_casualties_per_1000_hours,other_casualties_per_1000_hours,late_fatal_share_pct,other_fatal_share_pct")
for row in summary:
    print(",".join([row[0]] + [f"{x:.6f}" for x in row[1:]]))
print("highest_hourly_casualty_rate")
print(values1.loc[values1.pedestrians_per_1000_calendar_hour_occurrences.idxmax()].to_dict())
print("highest_hourly_fatal_share")
print(values2.loc[values2.pedestrian_death_crash_share_percent.idxmax()].to_dict())
