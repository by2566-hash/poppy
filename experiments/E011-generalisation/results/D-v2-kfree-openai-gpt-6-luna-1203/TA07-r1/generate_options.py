from __future__ import annotations

import json
from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "out"
DATA = ROOT / "data" / "crashes.parquet"

query = f"""
WITH source AS (
    SELECT *,
        year(crash_date) AS yr,
        extract(isodow FROM crash_date) BETWEEN 1 AND 5 AS weekday,
        ((extract(hour FROM crash_time) BETWEEN 7 AND 9)
          OR (extract(hour FROM crash_time) BETWEEN 16 AND 18)) AS rush_hour
    FROM read_parquet('{DATA.as_posix()}')
), yearly AS (
    SELECT yr,
        count(*) FILTER (WHERE weekday AND rush_hour) AS rush_hour_crashes,
        sum(coalesce(number_of_persons_injured, 0))
            FILTER (WHERE weekday AND rush_hour) AS people_injured,
        sum(coalesce(number_of_persons_killed, 0))
            FILTER (WHERE weekday AND rush_hour) AS people_killed,
        count(*) FILTER (
            WHERE weekday AND rush_hour
              AND (coalesce(number_of_persons_injured, 0) > 0
                   OR coalesce(number_of_persons_killed, 0) > 0)
        ) AS injury_or_fatal_crashes
    FROM source
    WHERE yr BETWEEN 2013 AND 2025
    GROUP BY yr
)
SELECT *,
    100.0 * injury_or_fatal_crashes / rush_hour_crashes
        AS injury_or_fatal_crash_pct
FROM yearly
ORDER BY yr
"""

df = duckdb.connect().execute(query).fetchdf()
df["weekdays_in_year"] = df["yr"].map(
    lambda year: len(pd.bdate_range(f"{year}-01-01", f"{year}-12-31"))
)
df["crashes_per_weekday"] = df["rush_hour_crashes"] / df["weekdays_in_year"]
df["people_injured_or_killed_per_weekday"] = (
    df["people_injured"] + df["people_killed"]
) / df["weekdays_in_year"]
df.to_csv(OUT / "values_1.csv", index=False)
df.to_csv(OUT / "values_2.csv", index=False)
df.to_csv(OUT / "values_3.csv", index=False)

plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10})


def make_chart(option_id: int, column: str, title: str, ylabel: str,
               color: str, value_format: str) -> None:
    fig, ax = plt.subplots(figsize=(10.5, 5.7))
    ax.plot(df["yr"], df[column], color=color, marker="o", linewidth=2.8,
            markersize=5.5)
    ax.set_title(title, fontsize=16, fontweight="bold", loc="left", pad=16)
    ax.text(0, 1.015,
            "Weekdays, 7–9:59 a.m. and 4–6:59 p.m. · full calendar years 2013–2025",
            transform=ax.transAxes, fontsize=9.5, color="#555555", va="bottom")
    ax.set_ylabel(ylabel)
    ax.set_xlabel("Year")
    ax.set_xticks(df["yr"].tolist())
    ax.tick_params(axis="x", rotation=45)
    ax.grid(axis="y", color="#d9d9d9", linewidth=0.8)
    ax.spines[["top", "right"]].set_visible(False)
    ax.margins(x=0.04)
    ax.annotate(value_format.format(df[column].iloc[0]),
                (df["yr"].iloc[0], df[column].iloc[0]),
                xytext=(7, 9), textcoords="offset points", color=color,
                fontweight="bold")
    ax.annotate(value_format.format(df[column].iloc[-1]),
                (df["yr"].iloc[-1], df[column].iloc[-1]),
                xytext=(-7, 9), textcoords="offset points", ha="right",
                color=color, fontweight="bold")
    fig.text(0.01, 0.01,
             "Source: NYC police-reported motor vehicle crashes. Counts are not adjusted for traffic volume.",
             fontsize=8, color="#555555")
    fig.tight_layout(rect=(0, 0.04, 1, 1))
    fig.savefig(OUT / f"option_{option_id}.png", dpi=180, bbox_inches="tight")
    plt.close(fig)


make_chart(1, "crashes_per_weekday",
           "Weekday rush-hour crash reports eased after 2018",
           "Police-reported crashes per calendar weekday", "#275D8C", "{:.1f}")
make_chart(2, "people_injured_or_killed_per_weekday",
           "Daily reported rush-hour injury toll remains below 2013",
           "People injured or killed per calendar weekday", "#B44C36", "{:.1f}")
make_chart(3, "injury_or_fatal_crash_pct",
           "A rising share of rush-hour crash reports involved injury or death",
           "Rush-hour crashes with injury or death (%)", "#6F5792", "{:.1f}%")

start, end = df.iloc[0], df.iloc[-1]
crash_change = (end.crashes_per_weekday / start.crashes_per_weekday - 1) * 100
people_change = (end.people_injured_or_killed_per_weekday /
                 start.people_injured_or_killed_per_weekday - 1) * 100
share_change = end.injury_or_fatal_crash_pct - start.injury_or_fatal_crash_pct

options = {
    "options": [
        {
            "id": 1,
            "metric": "Police-reported weekday rush-hour crashes per calendar weekday",
            "denominator": "Monday–Friday calendar days in the year",
            "grouping": "Year, 2013–2025",
            "chart_type": "Line chart",
            "reason": "Crash frequency is the clearest measure of how often police-reported rush-hour collisions occur.",
            "probability": 0.34,
            "answer": (f"Reported weekday rush-hour crashes declined from {start.crashes_per_weekday:.1f} to "
                       f"{end.crashes_per_weekday:.1f} per calendar weekday from 2013 to 2025 "
                       f"({abs(crash_change):.1f}% lower), after a sharp drop beginning in 2020."),
            "interpretation": ("This framing answers whether rush-hour crash frequency increased: the police-reported count per calendar weekday was relatively steady through 2019, then dropped sharply and remained below its 2013 level through 2025. It is defensible because it adjusts counts for the number of weekdays in each full year, but it leaves unanswered whether actual risk per trip changed because the data contain neither traffic exposure nor information on changes in crash reporting."),
        },
        {
            "id": 2,
            "metric": "People reported injured or killed in weekday rush-hour crashes per calendar weekday",
            "denominator": "Monday–Friday calendar days in the year",
            "grouping": "Year, 2013–2025",
            "chart_type": "Line chart",
            "reason": "The number of people harmed captures the annual human toll, including both crash frequency and crash consequences.",
            "probability": 0.38,
            "answer": (f"The reported rush-hour toll declined from {start.people_injured_or_killed_per_weekday:.1f} to "
                       f"{end.people_injured_or_killed_per_weekday:.1f} people injured or killed per calendar weekday "
                       f"from 2013 to 2025 ({abs(people_change):.1f}% lower)."),
            "interpretation": ("This framing answers whether the total reported human toll per weekday grew: people injured or killed per weekday ended below its 2013 level, despite a substantial rebound from its 2020 low through 2024. It is defensible as a population-level burden measure that accounts for different weekday counts, but it does not establish whether individual journeys became riskier because traffic exposure and changes in crash reporting are not measured here."),
        },
        {
            "id": 3,
            "metric": "Share of weekday rush-hour crash reports with at least one person injured or killed",
            "denominator": "All police-reported weekday rush-hour crashes in that year",
            "grouping": "Year, 2013–2025",
            "chart_type": "Line chart",
            "reason": "The injury-or-fatality share compares reported crash severity while controlling for changes in the total number of rush-hour crash reports.",
            "probability": 0.28,
            "answer": (f"The share of reported rush-hour crashes involving an injury or death increased from "
                       f"{start.injury_or_fatal_crash_pct:.1f}% in 2013 to {end.injury_or_fatal_crash_pct:.1f}% in 2025, "
                       f"a rise of {share_change:.1f} percentage points."),
            "interpretation": ("This framing answers whether reported rush-hour crashes became more likely to involve injury or death: that share rose from about one in five in 2013 to nearly one in two in 2025. It is defensible because it conditions on the crashes recorded, but it cannot show crash risk per journey and may also reflect changes in which crashes are reported or captured in the dataset."),
        },
    ]
}

(OUT / "options.json").write_text(json.dumps(options, indent=2) + "\n")
print(df.to_string(index=False))
print(f"2013–2025 changes: crashes {crash_change:.2f}%, people harmed {people_change:.2f}%, injury/fatal crash share {share_change:.2f} pp")
