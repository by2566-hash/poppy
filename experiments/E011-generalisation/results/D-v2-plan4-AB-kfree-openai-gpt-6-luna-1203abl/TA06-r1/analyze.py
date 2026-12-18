import json
from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "out"
DATA = str(ROOT / "data" / "crashes.parquet").replace("'", "''")
YEARS = (2013, 2025)

con = duckdb.connect()
con.execute(
    f"""
    CREATE VIEW crash_rows AS
    SELECT year(crash_date) AS year,
           CASE lower(trim(borough))
             WHEN 'bronx' THEN 'Bronx'
             WHEN 'manhattan' THEN 'Manhattan'
           END AS borough,
           number_of_motorist_injured AS motorist_injured,
           number_of_motorist_killed AS motorist_killed
    FROM read_parquet('{DATA}')
    WHERE year(crash_date) BETWEEN {YEARS[0]} AND {YEARS[1]}
      AND lower(trim(borough)) IN ('bronx', 'manhattan')
      AND number_of_motorist_injured IS NOT NULL
      AND number_of_motorist_killed IS NOT NULL
    """
)

definitions = {
    1: {
        "numerator": "crash rows with motorist_injured > 0 or motorist_killed > 0",
        "value": "100.0 * numerator / denominator",
        "ylabel": "Crashes with motorist injury or death (%)",
        "title": "Share of eligible reported crashes involving motorist injury or death\nBronx and Manhattan, 2013–2025",
        "subtitle": "Share of eligible reported crashes; not driver risk (no exposure denominator; motorist is not driver-only). Unknown boroughs excluded.",
    },
    2: {
        "numerator": "sum of motorist_injured plus motorist_killed",
        "value": "100.0 * numerator / denominator",
        "ylabel": "Motorist casualties per 100 reported crashes",
        "title": "Motorist casualties per 100 reported crashes\nBronx and Manhattan, 2013–2025",
        "subtitle": "Casualties are motorist injuries plus deaths; not driver risk (no exposure denominator; motorist is not driver-only). Unknown boroughs excluded.",
    },
}

for option_id, definition in definitions.items():
    if option_id == 1:
        query = """
        SELECT year, borough,
               sum(CASE WHEN motorist_injured > 0 OR motorist_killed > 0 THEN 1 ELSE 0 END)::BIGINT AS numerator,
               count(*)::BIGINT AS denominator,
               100.0 * sum(CASE WHEN motorist_injured > 0 OR motorist_killed > 0 THEN 1 ELSE 0 END) / count(*) AS metric_value
        FROM crash_rows GROUP BY year, borough ORDER BY year, borough
        """
    else:
        query = """
        SELECT year, borough,
               sum(motorist_injured + motorist_killed)::BIGINT AS numerator,
               count(*)::BIGINT AS denominator,
               100.0 * sum(motorist_injured + motorist_killed) / count(*) AS metric_value
        FROM crash_rows GROUP BY year, borough ORDER BY year, borough
        """
    data = con.execute(query).fetchdf()
    data["metric_value"] = data["metric_value"].astype(float)
    data.to_csv(OUT / f"values_{option_id}.csv", index=False, float_format="%.6f")

    fig, ax = plt.subplots(figsize=(10, 5.8))
    for borough in ("Bronx", "Manhattan"):
        series = data[data["borough"] == borough]
        ax.plot(series["year"], series["metric_value"], marker="o", linewidth=2, label=borough)
    ax.set_title(definition["title"], fontsize=14, pad=34)
    fig.text(0.5, 0.93, definition["subtitle"], ha="center", va="top", fontsize=8.5, wrap=True)
    ax.set_xlabel("Calendar year of crash")
    ax.set_ylabel(definition["ylabel"])
    ax.set_xticks(list(range(YEARS[0], YEARS[1] + 1, 2)))
    ax.grid(True, axis="y", alpha=0.3)
    ax.legend(title="Borough of crash")
    fig.tight_layout(rect=(0, 0, 1, 0.9))
    fig.savefig(OUT / f"option_{option_id}.png", dpi=180, bbox_inches="tight")
    plt.close(fig)
