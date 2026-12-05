from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "out"
PARQUET = str(ROOT / "data" / "crashes.parquet").replace("'", "''")
truck_conditions = [
    f"UPPER(TRIM(COALESCE(CAST(vehicle_type_code{i} AS VARCHAR), ''))) LIKE '%TRUCK%'"
    for i in range(1, 6)
]
truck_expr = " OR ".join(truck_conditions)

con = duckdb.connect()
con.execute(f"CREATE VIEW crashes AS SELECT * FROM read_parquet('{PARQUET}')")
values = con.execute(
    f"""
    SELECT
      YEAR(crash_date) AS year,
      COUNT(*) AS all_crashes,
      COUNT(*) FILTER (WHERE ({truck_expr})) AS truckcoded_crashes,
      COUNT(*) FILTER (WHERE ({truck_expr}) AND number_of_persons_killed IS NOT NULL) AS truckcoded_crashes_known_killed,
      COUNT(*) FILTER (WHERE ({truck_expr}) AND number_of_persons_killed > 0) AS fatal_truckcoded_crashes
    FROM crashes
    WHERE crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01'
    GROUP BY YEAR(crash_date)
    ORDER BY year
    """
).df()

values["fatal_truck_crashes_per_10000_all_crashes"] = (
    values["fatal_truckcoded_crashes"] / values["all_crashes"] * 10000
)
values["fatal_share_among_truckcoded_pct"] = (
    values["fatal_truckcoded_crashes"] / values["truckcoded_crashes_known_killed"] * 100
)

chart_specs = [
    {
        "id": 1,
        "metric_column": "fatal_truckcoded_crashes",
        "y_label": "Crashes with ≥1 person killed",
        "title": "Annual count of fatal crashes with an explicitly truck-coded vehicle\nNYC police-reported crashes, complete years 2013–2025",
        "footnote": "Truck = a vehicle type code containing TRUCK; partial years omitted. Not adjusted for truck exposure or possible coding changes.",
        "filename": "option_1.png",
        "csv_columns": ["year", "fatal_truckcoded_crashes"],
    },
    {
        "id": 2,
        "metric_column": "fatal_truck_crashes_per_10000_all_crashes",
        "y_label": "Fatal truck-coded crashes per 10,000 crashes",
        "title": "Fatal crashes with an explicitly truck-coded vehicle per 10,000 crashes\nNYC police-reported crashes, complete years 2013–2025",
        "footnote": "Denominator is all reported crashes, not truck exposure; partial years omitted. Truck requires a code containing TRUCK.",
        "filename": "option_2.png",
        "csv_columns": ["year", "fatal_truckcoded_crashes", "all_crashes", "fatal_truck_crashes_per_10000_all_crashes"],
    },
    {
        "id": 3,
        "metric_column": "fatal_share_among_truckcoded_pct",
        "y_label": "Truck-coded crashes with ≥1 person killed (%)",
        "title": "Fatal-crash share among crashes with an explicitly truck-coded vehicle\nNYC police-reported crashes, complete years 2013–2025",
        "footnote": "Denominator excludes missing killed counts; not an exposure-adjusted risk. Truck requires a code containing TRUCK.",
        "filename": "option_3.png",
        "csv_columns": ["year", "fatal_truckcoded_crashes", "truckcoded_crashes_known_killed", "fatal_share_among_truckcoded_pct"],
    },
]

for spec in chart_specs:
    data = values[spec["csv_columns"]].copy()
    data.to_csv(OUT / f"values_{spec['id']}.csv", index=False, float_format="%.6f")

    fig, ax = plt.subplots(figsize=(10, 5.8))
    ax.plot(values["year"], values[spec["metric_column"]], marker="o", linewidth=2.2, color="#136f8a")
    ax.set_xticks(values["year"])
    ax.tick_params(axis="x", rotation=45)
    ax.set_ylabel(spec["y_label"])
    ax.set_xlabel("Crash year")
    ax.grid(axis="y", alpha=0.25)
    ax.set_title(spec["title"], loc="left", fontsize=13, fontweight="bold", pad=16)
    fig.text(0.125, 0.025, spec["footnote"], ha="left", va="bottom", fontsize=8.5, color="#444444", wrap=True)
    fig.tight_layout(rect=(0, 0.08, 1, 1))
    fig.savefig(OUT / spec["filename"], dpi=180, bbox_inches="tight")
    plt.close(fig)

print("Saved annual values and three charts for 2013-2025.")
