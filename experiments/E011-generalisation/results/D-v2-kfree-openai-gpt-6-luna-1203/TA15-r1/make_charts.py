import json
from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


DATA = Path("data/crashes.parquet")
OUT = Path("out")
OUT.mkdir(parents=True, exist_ok=True)

db = duckdb.connect()
period_case = """
CASE
  WHEN (dow = 5 AND hr >= 22)
    OR (dow = 6 AND (hr < 4 OR hr >= 22))
    OR (dow = 0 AND hr < 4)
    THEN 'Weekend late night'
  WHEN (dow BETWEEN 1 AND 4 AND hr >= 22)
    OR (dow BETWEEN 2 AND 5 AND hr < 4)
    OR (dow = 0 AND hr >= 22)
    OR (dow = 1 AND hr < 4)
    THEN 'Weekday late night'
  WHEN dow IN (0, 6) THEN 'Weekend other hours'
  ELSE 'Weekday other hours'
END
"""

query = f"""
WITH dates AS (
  SELECT DISTINCT crash_date, EXTRACT(DOW FROM crash_date)::INT AS dow
  FROM read_parquet(?)
  WHERE crash_date IS NOT NULL
), hour_denominators AS (
  SELECT
    SUM(CASE WHEN dow = 5 THEN 2 WHEN dow = 6 THEN 6 WHEN dow = 0 THEN 4 ELSE 0 END) AS weekend_late,
    SUM(CASE WHEN dow = 0 THEN 2 WHEN dow BETWEEN 1 AND 4 THEN 6 WHEN dow = 5 THEN 4 ELSE 0 END) AS weekday_late,
    SUM(CASE WHEN dow IN (0, 6) THEN 18 ELSE 0 END) AS weekend_other,
    SUM(CASE WHEN dow BETWEEN 1 AND 5 THEN 18 ELSE 0 END) AS weekday_other
  FROM dates
), base AS (
  SELECT
    EXTRACT(DOW FROM crash_date)::INT AS dow,
    EXTRACT(HOUR FROM crash_time)::INT AS hr,
    COALESCE(number_of_pedestrians_injured, 0) AS ped_injured,
    COALESCE(number_of_pedestrians_killed, 0) AS ped_killed
  FROM read_parquet(?)
  WHERE crash_time IS NOT NULL AND crash_date IS NOT NULL
), grouped AS (
  SELECT *, ({period_case}) AS period
  FROM base
), aggregate_data AS (
  SELECT
    period,
    COUNT(*) AS all_reported_crashes,
    SUM(CASE WHEN ped_injured + ped_killed > 0 THEN 1 ELSE 0 END) AS pedestrian_casualty_crashes,
    SUM(CASE WHEN ped_killed > 0 THEN 1 ELSE 0 END) AS fatal_pedestrian_crashes,
    SUM(ped_injured) AS pedestrian_injured,
    SUM(ped_killed) AS pedestrian_killed,
    SUM(ped_injured + ped_killed) AS pedestrian_casualties
  FROM grouped
  GROUP BY period
), den AS (
  SELECT 'Weekend late night' AS period, weekend_late AS covered_calendar_hours FROM hour_denominators
  UNION ALL SELECT 'Weekday late night', weekday_late FROM hour_denominators
  UNION ALL SELECT 'Weekend other hours', weekend_other FROM hour_denominators
  UNION ALL SELECT 'Weekday other hours', weekday_other FROM hour_denominators
)
SELECT
  a.*,
  d.covered_calendar_hours,
  1000.0 * a.pedestrian_casualties / d.covered_calendar_hours AS casualties_per_1000_calendar_hours,
  1000.0 * a.pedestrian_casualty_crashes / a.all_reported_crashes AS pedestrian_casualty_crashes_per_1000_crashes,
  100.0 * a.fatal_pedestrian_crashes / a.pedestrian_casualty_crashes AS fatal_pedestrian_crash_pct
FROM aggregate_data a
JOIN den d USING (period)
"""

data = db.execute(query, [str(DATA), str(DATA)]).df()
periods = [
    "Weekend late night",
    "Weekday late night",
    "Weekend other hours",
    "Weekday other hours",
]
data["period"] = pd.Categorical(data["period"], categories=periods, ordered=True)
data = data.sort_values("period").reset_index(drop=True)
assert data["all_reported_crashes"].sum() == 2_269_187
assert data["pedestrian_casualty_crashes"].sum() == int(
    db.execute(
        "SELECT COUNT(*) FROM read_parquet(?) WHERE COALESCE(number_of_pedestrians_injured,0) + COALESCE(number_of_pedestrians_killed,0) > 0",
        [str(DATA)],
    ).fetchone()[0]
)

short_labels = [
    "Weekend late night\n(Fri/Sat nights, 10pm–4am)",
    "Weeknight late night\n(Sun–Thu nights, 10pm–4am)",
    "Weekend other hours\n(Sat/Sun, 4am–10pm)",
    "Weekday other hours\n(Mon–Fri, 4am–10pm)",
]
colors = ["#d1495b", "#edae49", "#5b8e7d", "#30638e"]
source_note = "NYC police-reported crashes, 2012-07-01 to 2026-06-11. Clock-hour denominators use calendar dates in the file."


def save_bar_chart(values, ylabel, title, subtitle, formatter, filename, footnote):
    fig, ax = plt.subplots(figsize=(10.5, 6.3))
    bars = ax.bar(range(len(values)), values, color=colors, width=0.68)
    ax.set_xticks(range(len(values)), short_labels)
    ax.set_ylabel(ylabel)
    ax.set_title(title, loc="left", fontsize=17, fontweight="bold", pad=18)
    ax.text(0, 1.015, subtitle, transform=ax.transAxes, ha="left", va="bottom", fontsize=10.5)
    ax.grid(axis="y", color="#d9d9d9", linewidth=0.8)
    ax.set_axisbelow(True)
    ax.spines[["top", "right"]].set_visible(False)
    ax.spines[["left", "bottom"]].set_color("#888888")
    ax.tick_params(axis="x", labelsize=9, length=0, pad=9)
    ax.tick_params(axis="y", labelsize=9, length=0)
    ax.set_ylim(0, max(values) * 1.22)
    for bar, value in zip(bars, values):
        ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + max(values) * 0.025,
                formatter(value), ha="center", va="bottom", fontsize=10, fontweight="bold")
    fig.text(0.01, 0.02, f"{footnote}\n{source_note}", ha="left", va="bottom", fontsize=8, color="#444444")
    fig.tight_layout(rect=(0, 0.11, 1, 0.93))
    fig.savefig(OUT / filename, dpi=180, bbox_inches="tight")
    plt.close(fig)


values1 = data[[
    "period", "pedestrian_injured", "pedestrian_killed", "pedestrian_casualties",
    "pedestrian_casualty_crashes", "all_reported_crashes", "covered_calendar_hours",
    "casualties_per_1000_calendar_hours",
]].copy()
for column in [
    "pedestrian_injured", "pedestrian_killed", "pedestrian_casualties",
    "pedestrian_casualty_crashes", "all_reported_crashes", "covered_calendar_hours",
]:
    values1[column] = values1[column].astype("int64")
values1["casualties_per_1000_calendar_hours"] = values1["casualties_per_1000_calendar_hours"].round(3)
values1.to_csv(OUT / "values_1.csv", index=False)
save_bar_chart(
    data["casualties_per_1000_calendar_hours"].tolist(),
    "Pedestrian injuries + deaths per 1,000 calendar hours",
    "Weekday daytime/evening has the highest casualty burden",
    "Reported pedestrian injuries and deaths, normalized by hours in each time group",
    lambda x: f"{x:,.1f}", "option_1.png",
    "This is a time-normalized count, not a rate per pedestrian or walking trip.",
)

values2 = data[[
    "period", "pedestrian_casualty_crashes", "all_reported_crashes",
    "pedestrian_casualty_crashes_per_1000_crashes",
]].copy()
for column in ["pedestrian_casualty_crashes", "all_reported_crashes"]:
    values2[column] = values2[column].astype("int64")
values2["pedestrian_casualty_crashes_per_1000_crashes"] = values2["pedestrian_casualty_crashes_per_1000_crashes"].round(3)
values2.to_csv(OUT / "values_2.csv", index=False)
save_bar_chart(
    data["pedestrian_casualty_crashes_per_1000_crashes"].tolist(),
    "Crashes with pedestrian injury/death per 1,000 reported crashes",
    "Pedestrian-casualty crashes are a smaller share at late-night weekends",
    "Share of all police-reported crash records in each time group",
    lambda x: f"{x:,.1f}", "option_2.png",
    "The denominator is all reported crashes, not pedestrian traffic or walking trips.",
)

values3 = data[[
    "period", "fatal_pedestrian_crashes", "pedestrian_casualty_crashes",
    "pedestrian_killed", "fatal_pedestrian_crash_pct",
]].copy()
for column in ["fatal_pedestrian_crashes", "pedestrian_casualty_crashes", "pedestrian_killed"]:
    values3[column] = values3[column].astype("int64")
values3["fatal_pedestrian_crash_pct"] = values3["fatal_pedestrian_crash_pct"].round(3)
values3.to_csv(OUT / "values_3.csv", index=False)
save_bar_chart(
    data["fatal_pedestrian_crash_pct"].tolist(),
    "Pedestrian-casualty crashes with at least one pedestrian death (%)",
    "Fatality share is highest in weekend late-night pedestrian crashes",
    "Among crashes in which at least one pedestrian was injured or killed",
    lambda x: f"{x:.2f}%", "option_3.png",
    "This compares severity conditional on a pedestrian-casualty crash, not pedestrian exposure.",
)

options = {
    "options": [
        {
            "id": 1,
            "metric": "Pedestrian casualties (injured plus killed) per 1,000 calendar hours",
            "denominator": "Calendar clock-hours represented by dates in the dataset for each period",
            "grouping": "Weekend late night (Fri/Sat nights, 10pm–4am), weekday late night (Sun–Thu nights, 10pm–4am), weekend other hours (Sat/Sun, 4am–10pm), weekday other hours (Mon–Fri, 4am–10pm)",
            "chart_type": "Bar chart",
            "reason": "A clock-hour-normalized casualty count compares absolute pedestrian harm across periods of different durations.",
            "probability": 0.4,
            "answer": "The records cannot establish per-pedestrian risk, but weekend late nights had 745.3 pedestrian casualties per 1,000 calendar hours, below the weekday other-hours peak of 1,492.8.",
            "interpretation": "This framing answers when the largest time-normalized burden of reported pedestrian injuries and deaths occurs, and the chart shows the highest burden in weekday other hours rather than weekend late nights. It is defensible for comparing reported casualty counts across unequal numbers of hours, but the data has no pedestrian counts or trip exposure to determine which period is most dangerous per pedestrian.",
        },
        {
            "id": 2,
            "metric": "Crashes with at least one pedestrian injured or killed per 1,000 reported crashes",
            "denominator": "All police-reported motor-vehicle crashes in the same time group",
            "grouping": "Weekend late night, weekday late night, weekend other hours, weekday other hours (same time definitions as option 1)",
            "chart_type": "Bar chart",
            "reason": "The share of all crash reports involving pedestrian casualties shows how pedestrian-injury crashes compare with the overall crash mix by time.",
            "probability": 0.35,
            "answer": "The records cannot establish pedestrian risk, but 49.0 of every 1,000 weekend-late-night crashes involved pedestrian casualties, compared with the highest share of 62.8 per 1,000 in weekday other hours.",
            "interpretation": "This framing answers what fraction of reported crashes involve pedestrian injury or death, and the chart shows that the fraction is highest in weekday other hours and lowest during weekend late nights. It is a defensible comparison of crash composition, but it does not measure pedestrian exposure or danger per walking trip and its denominator is motor-vehicle crashes.",
        },
        {
            "id": 3,
            "metric": "Share of pedestrian-casualty crashes with at least one pedestrian death",
            "denominator": "Crashes with at least one pedestrian injured or killed in the same time group",
            "grouping": "Weekend late night, weekday late night, weekend other hours, weekday other hours (same time definitions as option 1)",
            "chart_type": "Bar chart",
            "reason": "A fatal-crash share captures the severity of pedestrian-casualty crashes rather than their frequency.",
            "probability": 0.25,
            "answer": "The records cannot establish per-pedestrian risk, but 2.63% of weekend-late-night pedestrian-casualty crashes were fatal, the highest share across the four periods.",
            "interpretation": "This framing answers whether pedestrian-casualty crashes are more likely to involve a death at late-night weekends, and the chart shows the highest conditional fatality share there (162 fatal crashes among 6,170 pedestrian-casualty crashes). It is a defensible measure of crash severity, but it excludes crashes with no pedestrian casualty and does not measure a pedestrian's risk per trip or per hour exposed.",
        },
    ]
}
(OUT / "options.json").write_text(json.dumps(options, indent=2) + "\n")

print(data.to_string(index=False))
