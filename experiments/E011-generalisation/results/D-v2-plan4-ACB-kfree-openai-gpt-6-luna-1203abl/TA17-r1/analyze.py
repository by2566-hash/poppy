import calendar
from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
OUT = Path(__file__).resolve().parent
PARQUET = ROOT / "data" / "crashes.parquet"
YEAR_START = 2013
YEAR_END = 2025
HOLIDAY = "Year-end holiday window"
OTHER = "Other dates"
GROUPS = [HOLIDAY, OTHER]


def day_counts():
    counts = {HOLIDAY: 0, OTHER: 0}
    for year in range(YEAR_START, YEAR_END + 1):
        for month in range(1, 13):
            for day in range(1, calendar.monthrange(year, month)[1] + 1):
                group = HOLIDAY if (month == 1 and day == 1) or (month == 12 and day >= 24) else OTHER
                counts[group] += 1
    return counts


def query(sql):
    return duckdb.connect().execute(sql, [str(PARQUET), YEAR_START, YEAR_END]).fetchdf()


def grouped_query(outcomes, valid_condition="TRUE"):
    outcome_select = ""
    if outcomes:
        outcome_select = ", " + ", ".join(f"sum({c}) AS {c}" for c in outcomes)
    return query(
        """
        SELECT
          CASE WHEN (month(crash_date) = 12 AND day(crash_date) >= 24)
                     OR (month(crash_date) = 1 AND day(crash_date) = 1)
               THEN 'Year-end holiday window' ELSE 'Other dates' END AS period,
          count(*) AS crashes
        """ + outcome_select + """
        FROM read_parquet(?)
        WHERE year(crash_date) BETWEEN ? AND ?
          AND (""" + valid_condition + ") GROUP BY period"
    )


def save_chart(option_id, title, metric_label, values, footnote):
    fig, ax = plt.subplots(figsize=(8.3, 5.2))
    bars = ax.bar(values["period"], values["metric_value"], color=["#c5533f", "#4477aa"], width=0.58)
    ax.set_ylabel(metric_label)
    ax.set_title(title, loc="left", fontsize=13, weight="bold", pad=16)
    ax.grid(axis="y", alpha=0.25)
    ax.set_axisbelow(True)
    ax.tick_params(axis="x", labelrotation=0)
    span = max(values["metric_value"].max(), 1)
    for bar, value in zip(bars, values["metric_value"]):
        ax.annotate(f"{value:,.3f}".rstrip("0").rstrip("."),
                    (bar.get_x() + bar.get_width() / 2, bar.get_height()),
                    xytext=(0, 5), textcoords="offset points", ha="center", fontsize=10)
    fig.text(0.01, 0.015, footnote, ha="left", fontsize=8, color="#444444", wrap=True)
    ax.set_ylim(0, span * 1.18)
    fig.tight_layout(rect=(0, 0.07, 1, 1))
    fig.savefig(OUT / f"option_{option_id}.png", dpi=170, bbox_inches="tight")
    plt.close(fig)


days = day_counts()

# Option 1: all police-reported crashes divided by calendar days in each period.
crash_rows = grouped_query([])
values1 = pd.DataFrame({"period": GROUPS}).merge(crash_rows, on="period", how="left")
values1["calendar_days"] = values1["period"].map(days)
values1["metric_value"] = values1["crashes"] / values1["calendar_days"]
values1 = values1[["period", "calendar_days", "crashes", "metric_value"]]
values1 = values1.rename(columns={"crashes": "police_reported_crashes", "metric_value": "crashes_per_calendar_day"})
values1.to_csv(OUT / "values_1.csv", index=False)
save_chart(1,
           "Police-reported crashes per calendar day\nNYC crash rows, complete calendar years 2013–2025",
           "Crashes per calendar day", values1.rename(columns={"crashes_per_calendar_day": "metric_value"}),
           "Window = Dec 24–Jan 1; counts are not adjusted for traffic volume or travel exposure.")

# Option 2: total reported injured persons divided by crashes with known injury counts.
injury_rows = grouped_query(["number_of_persons_injured"], "number_of_persons_injured IS NOT NULL")
all_rows = grouped_query([])
values2 = pd.DataFrame({"period": GROUPS}).merge(injury_rows, on="period", how="left")
values2 = values2.merge(all_rows[["period", "crashes"]].rename(columns={"crashes": "all_crash_rows"}), on="period")
values2["rows_excluded_missing_injury_count"] = values2["all_crash_rows"] - values2["crashes"]
values2["metric_value"] = values2["number_of_persons_injured"] / values2["crashes"]
values2 = values2[["period", "crashes", "number_of_persons_injured", "rows_excluded_missing_injury_count", "metric_value"]]
values2 = values2.rename(columns={"crashes": "crashes_with_known_injury_count", "number_of_persons_injured": "reported_persons_injured", "metric_value": "injured_persons_per_crash"})
values2.to_csv(OUT / "values_2.csv", index=False)
save_chart(2,
           "Reported persons injured per crash\nCrashes with known injury count, complete years 2013–2025",
           "Injured persons per crash", values2.rename(columns={"injured_persons_per_crash": "metric_value"}),
           "Window = Dec 24–Jan 1; excludes 18 rows with missing injury counts; not exposure-adjusted.")

# Option 3: reported injured plus killed persons divided by calendar days.
casualty_rows = grouped_query(
    ["number_of_persons_injured", "number_of_persons_killed"],
    "number_of_persons_injured IS NOT NULL AND number_of_persons_killed IS NOT NULL",
)
values3 = pd.DataFrame({"period": GROUPS}).merge(casualty_rows, on="period", how="left")
values3 = values3.merge(all_rows[["period", "crashes"]].rename(columns={"crashes": "all_crash_rows"}), on="period")
values3["rows_excluded_missing_either_outcome"] = values3["all_crash_rows"] - values3["crashes"]
values3["reported_casualties"] = values3["number_of_persons_injured"] + values3["number_of_persons_killed"]
values3["calendar_days"] = values3["period"].map(days)
values3["metric_value"] = values3["reported_casualties"] / values3["calendar_days"]
values3 = values3[["period", "calendar_days", "crashes", "rows_excluded_missing_either_outcome", "number_of_persons_injured", "number_of_persons_killed", "reported_casualties", "metric_value"]]
values3 = values3.rename(columns={"crashes": "crashes_with_both_outcomes_known", "number_of_persons_injured": "reported_persons_injured", "number_of_persons_killed": "reported_persons_killed", "metric_value": "casualties_per_calendar_day"})
values3.to_csv(OUT / "values_3.csv", index=False)
save_chart(3,
           "Reported persons injured plus killed per calendar day\nCrashes with both outcomes known, complete years 2013–2025",
           "Reported injured + killed persons per calendar day", values3.rename(columns={"casualties_per_calendar_day": "metric_value"}),
           "Window = Dec 24–Jan 1; excludes 42 rows missing either outcome; not exposure-adjusted.")
