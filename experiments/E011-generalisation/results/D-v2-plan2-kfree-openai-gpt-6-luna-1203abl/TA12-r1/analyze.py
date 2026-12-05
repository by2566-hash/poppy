import csv
from pathlib import Path
import textwrap

import duckdb
import matplotlib.pyplot as plt


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "out"
PARQUET = str(ROOT / "data" / "crashes.parquet").replace("'", "''")
START_YEAR, END_YEAR = 2013, 2025

CONFIGS = {
    1: {
        "columns": ["number_of_persons_injured", "number_of_persons_killed"],
        "numerator": "COUNT(*) FILTER (WHERE number_of_persons_injured + number_of_persons_killed > 0)",
        "num_name": "crashes_with_injury_or_fatality",
        "scale": 100.0,
        "ylabel": "Crashes with ≥1 person injured or killed (%)",
        "title": "Crashes with ≥1 person injured or killed over time",
        "population": "Eligible NYC police-reported motor vehicle crashes",
        "metric_label": "share of crashes with at least one injured or killed person",
    },
    2: {
        "columns": ["number_of_persons_killed"],
        "numerator": "SUM(number_of_persons_killed)",
        "num_name": "persons_killed",
        "scale": 100.0,
        "ylabel": "Recorded persons killed per 100 crashes",
        "title": "Recorded deaths per 100 crashes over time",
        "population": "Eligible NYC police-reported motor vehicle crashes",
        "metric_label": "recorded persons killed per 100 crashes",
    },
    3: {
        "columns": ["number_of_persons_killed"],
        "numerator": "COUNT(*) FILTER (WHERE number_of_persons_killed > 0)",
        "num_name": "crashes_with_at_least_one_person_killed",
        "scale": 100.0,
        "ylabel": "Crashes with ≥1 person killed (%)",
        "title": "Crashes with ≥1 person killed over time",
        "population": "Eligible NYC police-reported motor vehicle crashes",
        "metric_label": "share of crashes with at least one person killed",
    },
}

FOOTNOTE = (
    "2013–2025 have full calendar date spans observed (record completeness unverified); partial 2012 and 2026 omitted. "
    "Rows missing the relevant outcome count are excluded; police reports only."
)


for option_id, cfg in CONFIGS.items():
    outcome_filter = " AND ".join(f'"{column}" IS NOT NULL' for column in cfg["columns"])
    query = f"""SELECT EXTRACT(YEAR FROM crash_date)::INTEGER AS year,
                       COUNT(*) AS eligible_crashes,
                       {cfg['numerator']} AS numerator
                FROM read_parquet('{PARQUET}')
                WHERE crash_date >= DATE '{START_YEAR}-01-01'
                  AND crash_date < DATE '{END_YEAR + 1}-01-01'
                  AND {outcome_filter}
                GROUP BY year ORDER BY year"""
    con = duckdb.connect()
    data = con.execute(query).fetchdf()
    con.close()
    data["metric_value"] = data["numerator"] * cfg["scale"] / data["eligible_crashes"]
    data.to_csv(OUT / f"values_{option_id}.csv", index=False, float_format="%.6f")

    fig, ax = plt.subplots(figsize=(10, 5.8))
    ax.plot(data["year"], data["metric_value"], marker="o", linewidth=2.2, color="#176B87")
    ax.set_xticks(data["year"])
    ax.tick_params(axis="x", labelrotation=45)
    ax.set_ylabel(cfg["ylabel"])
    ax.set_xlabel("Crash year")
    fig.suptitle(f"{cfg['title']}\n{cfg['population']}", x=0.08, y=0.98, ha="left", va="top", fontsize=14)
    fig.text(
        0.08,
        0.89,
        textwrap.fill(FOOTNOTE, width=112),
        ha="left",
        va="top",
        fontsize=8.5,
        color="#555555",
    )
    ax.grid(axis="y", alpha=0.25)
    ax.spines[["top", "right"]].set_visible(False)
    fig.subplots_adjust(top=0.82, bottom=0.18, left=0.10, right=0.98)
    fig.savefig(OUT / f"option_{option_id}.png", dpi=180, bbox_inches="tight")
    plt.close(fig)
