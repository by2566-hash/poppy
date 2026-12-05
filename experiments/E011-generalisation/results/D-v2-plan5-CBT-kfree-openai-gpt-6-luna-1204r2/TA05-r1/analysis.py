from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "out"
SOURCE = ROOT / "data" / "crashes.parquet"
VEHICLE_COLS = [f"vehicle_type_code{i}" for i in range(1, 6)]
SUV_PATTERN = r"(?i)(^|[^A-Z0-9])(SUV|SPORT[[:space:]/-]*UTILITY|SUBURBAN|SUBN)([^A-Z0-9]|$)"
SEDAN_PATTERN = r"(?i)(^|[^A-Z])SEDAN([^A-Z]|$)"


def group_predicate(pattern):
    return " OR ".join(
        f"regexp_matches(coalesce(CAST({col} AS VARCHAR), ''), '{pattern}')"
        for col in VEHICLE_COLS
    )


con = duckdb.connect()
groups_sql = f"""
WITH selected AS (
    SELECT
        CAST(EXTRACT(YEAR FROM crash_date) AS INTEGER) AS year,
        number_of_persons_injured,
        number_of_persons_killed,
        ({group_predicate(SUV_PATTERN)}) AS involves_suv_code,
        ({group_predicate(SEDAN_PATTERN)}) AS involves_sedan_code
    FROM read_parquet(?)
    WHERE crash_date >= DATE '2017-01-01'
      AND crash_date < DATE '2026-01-01'
), grouped AS (
    SELECT year, 'SUV / sport-utility coded' AS vehicle_group,
           number_of_persons_injured, number_of_persons_killed
    FROM selected
    WHERE involves_suv_code
    UNION ALL
    SELECT year, 'Sedan coded' AS vehicle_group,
           number_of_persons_injured, number_of_persons_killed
    FROM selected
    WHERE involves_sedan_code
)
"""

for option_id, outcome, measure, title, subtitle in [
    (
        1,
        "number_of_persons_injured",
        "Crash rows with at least one person injured",
        "Injury-involved crash share, NYC, 2017–2025",
        "SUV/sport-utility/station-wagon-coded vs sedan-coded crash groups; a crash may be in both.",
    ),
    (
        2,
        "number_of_persons_killed",
        "Crash rows with at least one person killed",
        "Fatal-crash share, NYC, 2017–2025",
        "SUV/sport-utility/station-wagon-coded vs sedan-coded crash groups; a crash may be in both.",
    ),
]:
    query = groups_sql + f"""
    SELECT year, vehicle_group,
           count(*) FILTER (WHERE {outcome} > 0) AS numerator,
           count(*) AS denominator,
           count(*) FILTER (WHERE {outcome} > 0)::DOUBLE / count(*) AS share
    FROM grouped
    WHERE {outcome} IS NOT NULL AND {outcome} >= 0
    GROUP BY year, vehicle_group
    ORDER BY year, vehicle_group
    """
    values = con.execute(query, [str(SOURCE)]).df()
    values["percent"] = values["share"] * 100
    values["metric"] = measure
    values["population_definition"] = (
        "One crash row if any of vehicle_type_code1-5 matches SUV/sport utility/Suburban/SUBN "
        "or sedan (whole-word SEDAN, including 2 dr/4 dr sedan); 2017-2025 full years; "
        "one count per qualifying group, groups may overlap."
    )
    values.to_csv(OUT / f"values_{option_id}.csv", index=False, float_format="%.8f")

    fig, ax = plt.subplots(figsize=(10.5, 6.2))
    colors = {"SUV / sport-utility coded": "#c65353", "Sedan coded": "#246a8a"}
    for group in colors:
        series = values[values.vehicle_group == group]
        ax.plot(series.year, series.percent, marker="o", linewidth=2.3, markersize=5.5,
                color=colors[group], label=group)
    ax.set_xticks(sorted(values.year.unique()))
    ax.set_ylabel("Qualifying crash rows (%)")
    ax.set_xlabel("Crash year (full calendar years)")
    ax.grid(axis="y", color="#d9d9d9", linewidth=0.8)
    ax.spines[["top", "right"]].set_visible(False)
    ax.legend(frameon=False, ncol=2, loc="upper right")
    fig.suptitle(title, fontsize=16, fontweight="bold", y=0.98)
    ax.set_title(subtitle, fontsize=10, color="#444444", pad=13)
    fig.text(
        0.5, 0.015,
        "Crash-level outcomes are not attributable to an individual vehicle; the combined "
        "station-wagon/sport-utility label is an SUV proxy. Vehicle-type availability also changes over time.",
        ha="center", fontsize=8.5, color="#555555",
    )
    fig.tight_layout(rect=[0.04, 0.06, 0.98, 0.92])
    fig.savefig(OUT / f"option_{option_id}.png", dpi=180, bbox_inches="tight")
    plt.close(fig)
