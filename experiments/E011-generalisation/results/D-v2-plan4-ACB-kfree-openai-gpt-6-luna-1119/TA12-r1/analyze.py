from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "out"
DATA = ROOT / "data" / "crashes.parquet"
con = duckdb.connect()
con.execute(f"CREATE VIEW crashes AS SELECT * FROM read_parquet('{DATA}')")

annual = con.execute(
    """SELECT YEAR(crash_date) AS year,
              COUNT(*) AS all_crash_rows,
              COUNT(*) FILTER (
                  WHERE number_of_persons_injured IS NOT NULL
                    AND number_of_persons_killed IS NOT NULL
              ) AS eligible_crash_rows,
              SUM(number_of_persons_injured) FILTER (
                  WHERE number_of_persons_injured IS NOT NULL
                    AND number_of_persons_killed IS NOT NULL
              ) AS persons_injured,
              SUM(number_of_persons_killed) FILTER (
                  WHERE number_of_persons_injured IS NOT NULL
                    AND number_of_persons_killed IS NOT NULL
              ) AS persons_killed,
              COUNT(*) FILTER (
                  WHERE number_of_persons_injured IS NOT NULL
                    AND number_of_persons_killed IS NOT NULL
                    AND (number_of_persons_injured > 0 OR number_of_persons_killed > 0)
              ) AS crashes_with_casualty
       FROM crashes
       WHERE crash_date >= DATE '2013-01-01'
         AND crash_date < DATE '2026-01-01'
       GROUP BY year ORDER BY year"""
).df()
con.close()

annual["persons_with_injury_or_death"] = annual["persons_injured"] + annual["persons_killed"]
annual["persons_per_crash"] = (
    annual["persons_with_injury_or_death"] / annual["eligible_crash_rows"]
)
annual["crashes_without_casualty"] = (
    annual["eligible_crash_rows"] - annual["crashes_with_casualty"]
)
annual["crashes_with_casualty_pct"] = (
    100 * annual["crashes_with_casualty"] / annual["eligible_crash_rows"]
)

plot_specs = [
    {
        "id": 1,
        "column": "persons_per_crash",
        "ylabel": "Reported injured or killed people per crash",
        "title": "Reported injured + killed people per eligible crash\nNYC police-reported crashes, full calendar years 2013–2025",
        "limitation": "Average casualties per crash does not show the full severity distribution or account for reporting and crash mix.",
        "csv_columns": [
            "year", "eligible_crash_rows", "persons_injured", "persons_killed",
            "persons_with_injury_or_death", "persons_per_crash",
        ],
    },
    {
        "id": 2,
        "column": "crashes_with_casualty_pct",
        "ylabel": "Crashes with ≥1 injured or killed person (%)",
        "title": "Share of eligible crashes with ≥1 injured or killed person\nNYC police-reported crashes, full calendar years 2013–2025",
        "limitation": "This share measures casualty occurrence, not how severe casualty crashes were; reporting and crash mix may change.",
        "csv_columns": [
            "year", "eligible_crash_rows", "crashes_with_casualty",
            "crashes_without_casualty", "crashes_with_casualty_pct",
        ],
    },
]

for spec in plot_specs:
    option_id = spec["id"]
    annual[spec["csv_columns"]].to_csv(OUT / f"values_{option_id}.csv", index=False)
    fig, ax = plt.subplots(figsize=(10, 5.8))
    ax.plot(
        annual["year"], annual[spec["column"]],
        marker="o", linewidth=2.2, markersize=5.5, color="#176B87",
    )
    ax.set_xticks(annual["year"])
    ax.tick_params(axis="x", rotation=45)
    ax.set_xlabel("Crash year")
    ax.set_ylabel(spec["ylabel"])
    ax.grid(axis="y", alpha=0.25)
    ax.spines[["top", "right"]].set_visible(False)
    fig.suptitle(spec["title"], fontsize=14, fontweight="bold", y=0.98)
    fig.text(0.5, 0.015, f"Limitation: {spec['limitation']}", ha="center", fontsize=8.5)
    fig.tight_layout(rect=(0, 0.06, 1, 0.90))
    fig.savefig(OUT / f"option_{option_id}.png", dpi=180, bbox_inches="tight")
    plt.close(fig)
