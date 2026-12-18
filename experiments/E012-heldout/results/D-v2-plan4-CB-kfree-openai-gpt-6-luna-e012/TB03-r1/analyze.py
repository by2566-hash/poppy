import csv
from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "out"
DATA = ROOT / "data" / "crashes.parquet"
START_YEAR, END_YEAR = 2016, 2025
UNKNOWN_TOKENS = "'unknown', 'unk', 'unspecified', 'n/a', 'na', 'none', 'not provided', 'not known', 'null', 'not available', 'not entered', 'not applicable', 'no street', 'no name', 'no cross street', '0', '-', '?'"
OFFSTREET_TOKENS = "'off street', 'off-street', 'off road', 'off-road', 'parking lot'"

con = duckdb.connect()
usable_cross = f"cross_street_name IS NOT NULL AND trim(CAST(cross_street_name AS VARCHAR)) <> '' AND lower(trim(CAST(cross_street_name AS VARCHAR))) NOT IN ({UNKNOWN_TOKENS}) AND lower(trim(CAST(cross_street_name AS VARCHAR))) NOT IN ({OFFSTREET_TOKENS})"
usable_on = f"on_street_name IS NOT NULL AND trim(CAST(on_street_name AS VARCHAR)) <> '' AND lower(trim(CAST(on_street_name AS VARCHAR))) NOT IN ({UNKNOWN_TOKENS}) AND lower(trim(CAST(on_street_name AS VARCHAR))) NOT IN ({OFFSTREET_TOKENS})"
query = f"""
WITH eligible AS (
    SELECT year(crash_date) AS year,
           CASE
             WHEN {usable_cross} THEN 'Intersection-coded'
             WHEN NOT ({usable_cross}) AND ({usable_on}) THEN 'Midblock proxy'
             ELSE 'Unknown/other location'
           END AS location_group,
           number_of_persons_injured AS injured,
           number_of_persons_killed AS killed
    FROM read_parquet(?)
    WHERE year(crash_date) BETWEEN {START_YEAR} AND {END_YEAR}
      AND number_of_persons_injured IS NOT NULL
      AND number_of_persons_killed IS NOT NULL
)
SELECT year, location_group,
       count(*) AS eligible_crash_records,
       count(*) FILTER (WHERE injured > 0 OR killed > 0) AS injury_or_death_crashes,
       sum(injured + killed) AS reported_persons_injured_or_killed
FROM eligible
GROUP BY year, location_group
ORDER BY year, location_group
"""
data = con.execute(query, [str(DATA)]).df()
if data.empty or data["year"].min() != START_YEAR or data["year"].max() != END_YEAR:
    raise RuntimeError("Analysis output does not cover all final-plan years")

data["injury_or_death_share"] = data["injury_or_death_crashes"] / data["eligible_crash_records"]
data["persons_harmed_per_crash"] = data["reported_persons_injured_or_killed"] / data["eligible_crash_records"]
data[["year", "location_group", "eligible_crash_records", "injury_or_death_crashes", "injury_or_death_share"]].to_csv(
    OUT / "values_1.csv", index=False, float_format="%.8f"
)
data[["year", "location_group", "eligible_crash_records", "reported_persons_injured_or_killed", "persons_harmed_per_crash"]].to_csv(
    OUT / "values_2.csv", index=False, float_format="%.8f"
)

colors = {
    "Intersection-coded": "#d1495b",
    "Midblock proxy": "#176b87",
    "Unknown/other location": "#8a8f98",
}
order = ["Intersection-coded", "Midblock proxy", "Unknown/other location"]

def make_chart(metric_column, ylabel, title, footnote, output, percent=False):
    fig, ax = plt.subplots(figsize=(11.5, 7.2), dpi=180)
    fig.subplots_adjust(left=0.10, right=0.83, top=0.80, bottom=0.13)
    for group in order:
        subset = data[data["location_group"] == group].sort_values("year")
        vals = subset[metric_column] * (100 if percent else 1)
        ax.plot(subset["year"], vals, marker="o", linewidth=2.5, markersize=5.5,
                color=colors[group], label=group)
        if len(subset):
            ax.annotate(f"{vals.iloc[-1]:.1f}{'%' if percent else ''}",
                        (subset["year"].iloc[-1], vals.iloc[-1]),
                        xytext=(9, 0), textcoords="offset points", va="center",
                        color=colors[group], fontsize=9, fontweight="bold")
    ax.set_xticks(list(range(START_YEAR, END_YEAR + 1)))
    ax.set_xlim(START_YEAR - 0.25, END_YEAR + 0.65)
    ax.set_ylabel(ylabel, fontsize=11)
    ax.set_xlabel("Calendar year", fontsize=11)
    ax.grid(axis="y", color="#d9dde3", linewidth=0.8)
    ax.spines[["top", "right"]].set_visible(False)
    ax.spines[["left", "bottom"]].set_color("#aeb4bd")
    ax.tick_params(colors="#42464d")
    fig.suptitle(title, x=0.10, y=0.955, ha="left", fontsize=17, fontweight="bold", color="#20252b")
    fig.text(0.10, 0.89, footnote, ha="left", va="top", fontsize=9.5, color="#555b63", wrap=True)
    ax.legend(frameon=False, loc="upper left", bbox_to_anchor=(1.005, 1.01), fontsize=9)
    fig.savefig(OUT / output, bbox_inches="tight", facecolor="white")
    plt.close(fig)


make_chart(
    "injury_or_death_share",
    "Crash records with ≥1 person injured or killed (%)",
    "Share of NYC reported crashes involving injury or death, 2016–2025",
    "Eligible crashes have both injury and death counts recorded. Midblock is a street-field proxy; no exposure denominator is available.",
    "option_1.png",
    percent=True,
)
make_chart(
    "persons_harmed_per_crash",
    "Reported persons injured or killed per crash record",
    "Reported people injured or killed per NYC crash, 2016–2025",
    "Eligible crashes have both injury and death counts recorded. Midblock is a street-field proxy; this is not per-trip risk.",
    "option_2.png",
)

print(f"Wrote chart and values for {len(data)} year/location groups")
