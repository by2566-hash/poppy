import calendar
from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


DATA = "./data/crashes.parquet"
OUT = Path("./out")
YEARS = range(2013, 2026)
SEASONS = ["Winter", "Spring", "Summer", "Fall"]
SEASON_CASE = """CASE
    WHEN EXTRACT(month FROM crash_date) IN (12, 1, 2) THEN 'Winter'
    WHEN EXTRACT(month FROM crash_date) IN (3, 4, 5) THEN 'Spring'
    WHEN EXTRACT(month FROM crash_date) IN (6, 7, 8) THEN 'Summer'
    ELSE 'Fall'
END"""


def calendar_days(months):
    return sum(
        calendar.monthrange(year, month)[1]
        for year in YEARS
        for month in months
    )


def season_days():
    return {
        "Winter": calendar_days((12, 1, 2)),
        "Spring": calendar_days((3, 4, 5)),
        "Summer": calendar_days((6, 7, 8)),
        "Fall": calendar_days((9, 10, 11)),
    }


def query_option(option_id, columns, numerator_sql, missing_filter, metric_label,
                 population_label, limitation):
    con = duckdb.connect()
    where = "crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01'"
    if missing_filter:
        where += " AND " + " AND ".join(f"{column} IS NOT NULL" for column in missing_filter)
    selected = ", ".join([SEASON_CASE + " AS season", "COUNT(*) AS crash_rows", numerator_sql + " AS numerator"])
    sql = f"SELECT {selected} FROM read_parquet('{DATA}') WHERE {where} GROUP BY season"
    result = con.execute(sql).df().set_index("season")
    days = season_days()
    records = []
    for season in SEASONS:
        numerator = int(result.loc[season, "numerator"])
        records.append({
            "season": season,
            "numerator": numerator,
            "eligible_crash_rows": int(result.loc[season, "crash_rows"]),
            "calendar_days": days[season],
            "metric_per_calendar_day": numerator / days[season],
        })
    values = pd.DataFrame(records)
    values.to_csv(OUT / f"values_{option_id}.csv", index=False)

    fig, ax = plt.subplots(figsize=(9, 5.6))
    bars = ax.bar(values["season"], values["metric_per_calendar_day"], color=["#617A8A", "#64A88F", "#E9A23B", "#8C78A8"])
    ax.set_ylabel(metric_label)
    ax.set_xlabel("Meteorological season")
    ax.set_title(f"{metric_label} by season\n{population_label}", fontsize=13, pad=18)
    ax.grid(axis="y", alpha=0.25)
    ax.set_axisbelow(True)
    for bar, value in zip(bars, values["metric_per_calendar_day"]):
        ax.annotate(f"{value:,.2f}", (bar.get_x() + bar.get_width() / 2, bar.get_height()),
                    xytext=(0, 5), textcoords="offset points", ha="center", fontsize=9)
    fig.text(0.5, 0.015, limitation, ha="center", fontsize=8.5, wrap=True)
    fig.tight_layout(rect=(0, 0.06, 1, 1))
    fig.savefig(OUT / f"option_{option_id}.png", dpi=170, bbox_inches="tight")
    plt.close(fig)
    print(option_id, values.to_dict(orient="records"))


OUT.mkdir(exist_ok=True)
query_option(
    1,
    ["crash_date"],
    "COUNT(*)",
    [],
    "Police-reported crashes per calendar day",
    "All police-reported motor-vehicle crashes, complete years 2013-2025",
    "Limitation: crash frequency is not adjusted for traffic or travel exposure and does not measure crash severity.",
)
query_option(
    2,
    ["crash_date", "number_of_persons_injured", "number_of_persons_killed"],
    "SUM(number_of_persons_injured + number_of_persons_killed)",
    ["number_of_persons_injured", "number_of_persons_killed"],
    "Recorded persons injured or killed per calendar day",
    "Crashes with both person counts recorded, complete years 2013-2025",
    "Limitation: combines injuries and deaths and is not adjusted for traffic or travel exposure.",
)
query_option(
    3,
    ["crash_date", "number_of_persons_killed"],
    "SUM(number_of_persons_killed)",
    ["number_of_persons_killed"],
    "Recorded persons killed per calendar day",
    "Crashes with death counts recorded, complete years 2013-2025",
    "Limitation: focuses only on deaths and is not adjusted for traffic or travel exposure.",
)
