from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = Path(__file__).resolve().parent
PARQUET = str(ROOT / "data" / "crashes.parquet")

definitions = {
    1: {
        "column": None,
        "csv_column": "reported_crashes",
        "title": "Reported crashes on Manhattan streets, 2013–2025",
        "subtitle": "Top 15 recorded street labels · counts are not adjusted for traffic or road length",
        "color": "#176B87",
        "unit": "crashes",
    },
    2: {
        "column": "number_of_persons_injured",
        "csv_column": "persons_reported_injured",
        "title": "People injured in Manhattan crashes by street, 2013–2025",
        "subtitle": "Top 15 recorded street labels · no traffic or road-length denominator",
        "color": "#C65D31",
        "unit": "people injured",
    },
    3: {
        "column": "number_of_persons_killed",
        "csv_column": "persons_reported_killed",
        "title": "People killed in Manhattan crashes by street, 2013–2025",
        "subtitle": "Top 15 recorded street labels · totals do not measure per-trip or per-mile risk",
        "color": "#702963",
        "unit": "people killed",
    },
}

con = duckdb.connect()
for option, definition in definitions.items():
    if definition["column"] is None:
        aggregate = "count(*)"
        outcome_filter = ""
    else:
        col = definition["column"]
        aggregate = f"sum({col})"
        outcome_filter = f"AND {col} IS NOT NULL"

    query = f"""
        SELECT upper(trim(on_street_name)) AS street,
               {aggregate} AS value
        FROM read_parquet('{PARQUET}')
        WHERE crash_date >= DATE '2013-01-01'
          AND crash_date < DATE '2026-01-01'
          AND upper(trim(coalesce(borough, ''))) = 'MANHATTAN'
          AND on_street_name IS NOT NULL
          AND lower(trim(on_street_name)) NOT IN
              ('', 'unknown', 'unspecified', 'not known', 'not reported', 'n/a', 'na', 'none', 'null', '0')
          {outcome_filter}
        GROUP BY upper(trim(on_street_name))
        ORDER BY value DESC, street ASC
        LIMIT 15
    """
    data = con.execute(query).fetchdf()
    data["value"] = data["value"].astype("int64")
    output = data.rename(columns={"value": definition["csv_column"]})
    output.to_csv(OUT / f"values_{option}.csv", index=False)

    plotted = data.iloc[::-1]
    fig, ax = plt.subplots(figsize=(11.5, 7.2))
    fig.subplots_adjust(left=0.31, right=0.94, top=0.83, bottom=0.17)
    bars = ax.barh(plotted["street"], plotted["value"], color=definition["color"], height=0.72)
    ax.bar_label(bars, fmt="{:,.0f}", padding=5, fontsize=9, color="#252525")
    ax.set_title(definition["title"], loc="left", fontsize=17, fontweight="bold", pad=31)
    ax.text(0, 1.035, definition["subtitle"], transform=ax.transAxes,
            fontsize=10, color="#555555", va="bottom")
    ax.set_xlabel(f"Total {definition['unit']} (2013–2025)", fontsize=10, labelpad=10)
    ax.set_ylabel("")
    ax.grid(axis="x", color="#D9DEE2", linewidth=0.8)
    ax.set_axisbelow(True)
    ax.spines[["top", "right", "left"]].set_visible(False)
    ax.spines["bottom"].set_color("#9AA2A8")
    ax.tick_params(axis="y", length=0, labelsize=9)
    ax.tick_params(axis="x", colors="#444444", labelsize=9)
    ax.set_xlim(0, data["value"].max() * 1.16)
    fig.text(0.31, 0.075,
             "Source: NYC police-reported crash records · 69,575 Manhattan crashes with blank street labels excluded",
             fontsize=8.3, color="#555555")
    fig.text(0.31, 0.043, "Partial 2012 and 2026 are excluded.", fontsize=8.3, color="#555555")
    fig.savefig(OUT / f"option_{option}.png", dpi=200, facecolor="white")
    plt.close(fig)
