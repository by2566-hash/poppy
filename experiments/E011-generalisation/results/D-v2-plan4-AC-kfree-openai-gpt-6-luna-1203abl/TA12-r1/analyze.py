import json
from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "out"
DATA = (ROOT / "data" / "crashes.parquet").as_posix().replace("'", "''")
con = duckdb.connect()

specs = {
    1: {
        "metric": "Mean reported casualties per crash",
        "measure": "AVG(number_of_persons_injured + number_of_persons_killed)",
        "numerator": "reported_casualties",
        "denominator": "included_crashes",
    },
    2: {
        "metric": "Crashes with one or more reported injuries or deaths (%)",
        "measure": "100 * crashes_with_casualties / included_crashes",
        "numerator": "crashes_with_casualties",
        "denominator": "included_crashes",
    },
    3: {
        "metric": "Crashes with one or more reported deaths (%)",
        "measure": "100 * fatal_crashes / included_crashes",
        "numerator": "fatal_crashes",
        "denominator": "included_crashes",
    },
}

for plan_id, spec in specs.items():
    plan = json.loads((OUT / f"plan_{plan_id}.json").read_text())["final_plan"]
    first_year, last_year = map(int, plan["years"].replace("Calendar years ", "").replace(", inclusive", "").split(" through "))
    if plan_id == 1:
        query = f"""
            SELECT YEAR(crash_date) AS year,
                   COUNT(*) AS included_crashes,
                   SUM(number_of_persons_injured + number_of_persons_killed) AS reported_casualties,
                   AVG(number_of_persons_injured + number_of_persons_killed) AS metric_value
            FROM read_parquet('{DATA}')
            WHERE crash_date >= DATE '{first_year}-01-01'
              AND crash_date < DATE '{last_year + 1}-01-01'
              AND number_of_persons_injured IS NOT NULL
              AND number_of_persons_killed IS NOT NULL
            GROUP BY YEAR(crash_date) ORDER BY year
        """
        ylabel = "Reported injured + killed people per crash"
        color = "#355C9A"
    elif plan_id == 2:
        query = f"""
            SELECT YEAR(crash_date) AS year,
                   COUNT(*) AS included_crashes,
                   COUNT(*) FILTER (WHERE number_of_persons_injured + number_of_persons_killed > 0)
                       AS crashes_with_casualties,
                   100.0 * COUNT(*) FILTER (WHERE number_of_persons_injured + number_of_persons_killed > 0)
                       / COUNT(*) AS metric_value
            FROM read_parquet('{DATA}')
            WHERE crash_date >= DATE '{first_year}-01-01'
              AND crash_date < DATE '{last_year + 1}-01-01'
              AND number_of_persons_injured IS NOT NULL
              AND number_of_persons_killed IS NOT NULL
            GROUP BY YEAR(crash_date) ORDER BY year
        """
        ylabel = "Crashes with ≥1 reported injury or death (%)"
        color = "#2E7D65"
    else:
        query = f"""
            SELECT YEAR(crash_date) AS year,
                   COUNT(*) AS included_crashes,
                   COUNT(*) FILTER (WHERE number_of_persons_killed > 0) AS fatal_crashes,
                   100.0 * COUNT(*) FILTER (WHERE number_of_persons_killed > 0) / COUNT(*) AS metric_value
            FROM read_parquet('{DATA}')
            WHERE crash_date >= DATE '{first_year}-01-01'
              AND crash_date < DATE '{last_year + 1}-01-01'
              AND number_of_persons_killed IS NOT NULL
            GROUP BY YEAR(crash_date) ORDER BY year
        """
        ylabel = "Crashes with ≥1 reported death (%)"
        color = "#9A4D43"

    df = con.execute(query).df()
    if len(df) != last_year - first_year + 1:
        raise ValueError(f"Plan {plan_id}: unexpected calendar-year coverage: {df['year'].tolist()}")
    df.to_csv(OUT / f"values_{plan_id}.csv", index=False, float_format="%.8f")

    fig, ax = plt.subplots(figsize=(10, 5.7))
    ax.plot(df["year"], df["metric_value"], marker="o", color=color, linewidth=2.2, markersize=5)
    ax.set_title(f"{spec['metric']}\nNYC police-reported motor vehicle crashes, 2013–2025", pad=15, fontsize=14)
    ax.set_xlabel("Crash year")
    ax.set_ylabel(ylabel)
    ax.set_xticks(df["year"].astype(int))
    ax.tick_params(axis="x", rotation=45)
    ax.grid(axis="y", alpha=0.28)
    ax.spines[["top", "right"]].set_visible(False)
    fig.text(
        0.5,
        0.015,
        "Excludes partial 2012 and 2026; excludes crashes with missing required outcome counts. 2026 has 8,877 missing death counts.",
        ha="center",
        fontsize=8.5,
    )
    fig.tight_layout(rect=(0, 0.05, 1, 1))
    fig.savefig(OUT / f"option_{plan_id}.png", dpi=180)
    plt.close(fig)

con.close()
