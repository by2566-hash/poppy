import calendar
import csv
from pathlib import Path

import duckdb
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "out"
PARQUET = (ROOT / "data" / "crashes.parquet").as_posix().replace("'", "''")
SEASONS = {
    "Winter": (12, 1, 2),
    "Spring": (3, 4, 5),
    "Summer": (6, 7, 8),
    "Fall": (9, 10, 11),
}
YEARS = range(2013, 2026)
COLORS = {"Winter": "#496a81", "Spring": "#56a66c", "Summer": "#e59b36", "Fall": "#8b75a1"}


def days_by_season():
    return {
        season: sum(calendar.monthrange(year, month)[1] for year in YEARS for month in months)
        for season, months in SEASONS.items()
    }


def run_option(option_id, metric_kind):
    con = duckdb.connect()
    con.execute(f"CREATE VIEW crashes AS SELECT crash_date, number_of_persons_injured, number_of_persons_killed FROM read_parquet('{PARQUET}')")
    season_case = "CASE WHEN MONTH(crash_date) IN (12,1,2) THEN 'Winter' WHEN MONTH(crash_date) BETWEEN 3 AND 5 THEN 'Spring' WHEN MONTH(crash_date) BETWEEN 6 AND 8 THEN 'Summer' ELSE 'Fall' END"
    complete_filter = "number_of_persons_injured IS NOT NULL AND number_of_persons_killed IS NOT NULL"
    if metric_kind == "crashes_per_day":
        query = f"""SELECT {season_case} AS season, COUNT(*) AS numerator
            FROM crashes WHERE YEAR(crash_date) BETWEEN 2013 AND 2025
            GROUP BY season"""
    elif metric_kind == "harm_share":
        query = f"""SELECT {season_case} AS season,
            COUNT(*) FILTER (WHERE number_of_persons_injured > 0 OR number_of_persons_killed > 0) AS numerator,
            COUNT(*) AS denominator
            FROM crashes WHERE YEAR(crash_date) BETWEEN 2013 AND 2025 AND {complete_filter}
            GROUP BY season"""
    else:
        query = f"""SELECT {season_case} AS season,
            SUM(number_of_persons_injured + number_of_persons_killed) AS numerator
            FROM crashes WHERE YEAR(crash_date) BETWEEN 2013 AND 2025 AND {complete_filter}
            GROUP BY season"""
    result = con.execute(query).df().set_index("season")
    con.close()

    rows = []
    day_totals = days_by_season()
    for season in SEASONS:
        numerator = int(result.loc[season, "numerator"])
        if metric_kind == "harm_share":
            denominator = int(result.loc[season, "denominator"])
            value = numerator / denominator * 100
            unit = "percent"
        else:
            denominator = day_totals[season]
            value = numerator / denominator
            unit = "per calendar day"
        rows.append({
            "season": season,
            "numerator": numerator,
            "denominator": denominator,
            "value": value,
            "unit": unit,
        })

    values_path = OUT / f"values_{option_id}.csv"
    pd.DataFrame(rows).to_csv(values_path, index=False, float_format="%.8f")

    if option_id == 1:
        title = "Mean reported crashes per calendar day\nNYC police-reported crashes, 2013–2025"
        ylabel = "Reported crashes per calendar day"
        footnote = "Reported crash frequency, not risk per trip or mile; traffic exposure is unavailable."
        color = "#467b9c"
    elif option_id == 2:
        title = "Reported crashes involving injury or death\nNYC police-reported crashes with both totals present, 2013–2025"
        ylabel = "Crashes with ≥1 injured or killed person (%)"
        footnote = "Share among police-reported crashes; not harm risk per trip or mile."
        color = "#b85a52"
    else:
        title = "Recorded injured and killed persons per calendar day\nNYC police-reported crashes, 2013–2025"
        ylabel = "Persons injured or killed per calendar day"
        footnote = "Recorded counts, not risk per person exposed; traffic exposure is unavailable."
        color = "#845a91"

    frame = pd.DataFrame(rows)
    fig, ax = plt.subplots(figsize=(9, 5.3))
    bars = ax.bar(frame["season"], frame["value"], color=[COLORS[s] for s in frame["season"]], width=0.66)
    ax.set_title(title, loc="left", fontsize=14, fontweight="bold", pad=16)
    ax.set_ylabel(ylabel)
    ax.set_xlabel("Meteorological season (winter = Dec–Feb; spring = Mar–May; summer = Jun–Aug; fall = Sep–Nov)")
    ax.grid(axis="y", alpha=0.23)
    ax.set_axisbelow(True)
    ax.spines[["top", "right"]].set_visible(False)
    upper = max(frame["value"])
    ax.set_ylim(0, upper * 1.17 if upper else 1)
    for bar, value in zip(bars, frame["value"]):
        label = f"{value:.2f}%" if metric_kind == "harm_share" else f"{value:.1f}"
        ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + upper * 0.025, label,
                ha="center", va="bottom", fontsize=10)
    fig.text(0.01, 0.015, footnote, fontsize=9, color="#555555")
    fig.tight_layout(rect=(0, 0.06, 1, 1))
    fig.savefig(OUT / f"option_{option_id}.png", dpi=180, bbox_inches="tight")
    plt.close(fig)


run_option(1, "crashes_per_day")
run_option(2, "harm_share")
run_option(3, "people_harmed_per_day")
