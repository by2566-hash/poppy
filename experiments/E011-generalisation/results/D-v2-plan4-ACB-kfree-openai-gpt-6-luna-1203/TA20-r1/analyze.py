import csv
from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "out"
DATA = ROOT / "data" / "crashes.parquet"
data_path = str(DATA).replace("'", "''")
con = duckdb.connect()
con.execute(f"CREATE VIEW crashes AS SELECT crash_date, borough, on_street_name, number_of_persons_injured, number_of_persons_killed FROM read_parquet('{data_path}')")

street_filter = """lower(trim(coalesce(on_street_name, ''))) NOT IN
    ('', 'unknown', 'unspecified', 'not known', 'n/a', 'na', 'none', 'null', '0', 'other')"""
base_filter = f"""lower(trim(coalesce(borough, ''))) = 'manhattan'
    AND crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01'
    AND {street_filter}"""

analyses = [
    {
        "id": 1,
        "column": None,
        "metric_label": "Police-reported crashes",
        "title": "Top 10 Manhattan streets by police-reported crash count",
        "population": "Manhattan crash reports with named locations · full years 2013–2025\nStreet labels trimmed and uppercased",
        "footnote": "Source: NYC police-reported crash records. Counts are not exposure-adjusted risk; 69,575 Manhattan records with unusable street names are omitted.",
        "x_label": "Crash reports",
    },
    {
        "id": 2,
        "column": "number_of_persons_injured",
        "metric_label": "Reported person injuries",
        "title": "Top 10 Manhattan streets by reported person injuries",
        "population": "Manhattan crash reports with named locations · full years 2013–2025\nStreet labels trimmed and uppercased",
        "footnote": "Source: NYC police-reported crash records. Sum of reported injuries; 2 missing counts and 69,575 unusable street labels omitted. Not exposure-adjusted risk.",
        "x_label": "Reported persons injured",
    },
    {
        "id": 3,
        "column": "number_of_persons_killed",
        "metric_label": "Reported person deaths",
        "title": "Top 10 Manhattan streets by reported person deaths",
        "population": "Manhattan crash reports with named locations · full years 2013–2025\nStreet labels trimmed and uppercased",
        "footnote": "Source: NYC police-reported crash records. Sum of reported deaths; 1 missing count and 69,575 unusable street labels omitted. Not exposure-adjusted risk.",
        "x_label": "Reported persons killed",
    },
]

for spec in analyses:
    outcome_filter = f" AND {spec['column']} IS NOT NULL" if spec["column"] else ""
    value_expr = "count(*)" if spec["column"] is None else f"sum({spec['column']})"
    sql = f"""
        SELECT upper(trim(on_street_name)) AS street,
               {value_expr} AS value,
               count(*) AS crash_rows_included
        FROM crashes
        WHERE {base_filter}{outcome_filter}
        GROUP BY upper(trim(on_street_name))
        ORDER BY value DESC, street ASC
        LIMIT 10
    """
    result = con.execute(sql).df()
    result.insert(0, "rank", range(1, len(result) + 1))
    result.insert(1, "metric", spec["metric_label"])
    result.to_csv(OUT / f"values_{spec['id']}.csv", index=False, quoting=csv.QUOTE_MINIMAL)

    chart = result.iloc[::-1]
    fig, ax = plt.subplots(figsize=(12, 7.2))
    bars = ax.barh(chart["street"], chart["value"], color="#176B87")
    ax.bar_label(bars, labels=[f"{v:,.0f}" for v in chart["value"]], padding=5, fontsize=9)
    ax.set_xlabel(spec["x_label"])
    ax.set_ylabel("Recorded on-street name")
    ax.set_title(f"{spec['title']}\n{spec['population']}", loc="left", fontsize=15, weight="bold", pad=18)
    ax.spines[["top", "right", "left"]].set_visible(False)
    ax.grid(axis="x", color="#D9E2E8", linewidth=0.8)
    ax.set_axisbelow(True)
    ax.tick_params(axis="y", length=0, labelsize=9)
    ax.tick_params(axis="x", labelsize=9)
    fig.text(0.12, 0.025, spec["footnote"], fontsize=8.5, color="#394B59")
    fig.subplots_adjust(left=0.28, right=0.96, top=0.83, bottom=0.12)
    fig.savefig(OUT / f"option_{spec['id']}.png", dpi=180, facecolor="white")
    plt.close(fig)

print(result.to_string(index=False))
