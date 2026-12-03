import json
from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "out"
DATA = ROOT / "data" / "crashes.parquet"
POPULATION = "Police-reported Bronx and Manhattan crashes, full calendar years 2013-2025"
LIMITATION = "Partial answer: motorist counts include occupants, not just drivers; driving exposure is unavailable."

con = duckdb.connect()
parquet_path = str(DATA).replace("'", "''")
con.execute(f"CREATE VIEW crashes AS SELECT crash_date, borough, number_of_motorist_injured, number_of_motorist_killed FROM read_parquet('{parquet_path}')")

for option_id in (1, 2, 3):
    plan = json.loads((OUT / f"plan_{option_id}.json").read_text())["final_plan"]
    borough = "CASE lower(trim(borough)) WHEN 'bronx' THEN 'Bronx' WHEN 'manhattan' THEN 'Manhattan' END"
    base_filter = f"crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01' AND {borough} IS NOT NULL"
    required = "number_of_motorist_killed IS NOT NULL" if option_id == 3 else "number_of_motorist_injured IS NOT NULL AND number_of_motorist_killed IS NOT NULL"

    if option_id == 1:
        query = f"""
            SELECT year(crash_date) AS year, {borough} AS borough,
                   count(*) AS eligible_crashes,
                   sum(number_of_motorist_injured) AS motorist_injured,
                   sum(number_of_motorist_killed) AS motorist_killed,
                   sum(number_of_motorist_injured + number_of_motorist_killed) AS motorist_casualties,
                   sum(number_of_motorist_injured + number_of_motorist_killed) * 1.0 / count(*) AS casualties_per_crash
            FROM crashes WHERE {base_filter} AND {required}
            GROUP BY year, borough ORDER BY year, borough
        """
        y_column = "casualties_per_crash"
        y_label = "Recorded motorist injuries and deaths per reported crash"
        title_metric = "Recorded motorist casualties per reported crash"
        value_format = "{:.3f}"
    elif option_id == 2:
        query = f"""
            SELECT year(crash_date) AS year, {borough} AS borough,
                   count(*) AS eligible_crashes,
                   count(*) FILTER (WHERE number_of_motorist_injured > 0 OR number_of_motorist_killed > 0) AS crashes_with_motorist_casualty,
                   100.0 * count(*) FILTER (WHERE number_of_motorist_injured > 0 OR number_of_motorist_killed > 0) / count(*) AS crash_share_pct
            FROM crashes WHERE {base_filter} AND {required}
            GROUP BY year, borough ORDER BY year, borough
        """
        y_column = "crash_share_pct"
        y_label = "Crashes with a recorded motorist injury or death (%)"
        title_metric = "Share of reported crashes with a motorist injury or death"
        value_format = "{:.1f}%"
    else:
        query = f"""
            SELECT year(crash_date) AS year, {borough} AS borough,
                   count(*) AS eligible_crashes,
                   sum(number_of_motorist_killed) AS motorist_deaths,
                   10000.0 * sum(number_of_motorist_killed) / count(*) AS deaths_per_10000_crashes
            FROM crashes WHERE {base_filter} AND {required}
            GROUP BY year, borough ORDER BY year, borough
        """
        y_column = "deaths_per_10000_crashes"
        y_label = "Recorded motorist deaths per 10,000 reported crashes"
        title_metric = "Recorded motorist deaths per 10,000 reported crashes"
        value_format = "{:.2f}"

    values = con.execute(query).df()
    values.to_csv(OUT / f"values_{option_id}.csv", index=False, float_format="%.8f")

    fig, ax = plt.subplots(figsize=(10, 5.8))
    colors = {"Bronx": "#c44e52", "Manhattan": "#4c72b0"}
    for name in ("Bronx", "Manhattan"):
        subset = values[values["borough"] == name]
        ax.plot(subset["year"], subset[y_column], marker="o", markersize=4,
                linewidth=2, label=name, color=colors[name])
    ax.set_xlabel("Calendar year")
    ax.set_ylabel(y_label)
    ax.set_xticks(range(2013, 2026, 2))
    ax.set_xlim(2013, 2025)
    ax.grid(True, axis="y", alpha=0.25)
    ax.legend(title="Borough", frameon=False)
    fig.suptitle(f"{title_metric}\n{POPULATION}", fontsize=13, y=0.98)
    fig.text(0.5, 0.91, LIMITATION, ha="center", va="center", fontsize=9, color="#444444")
    fig.tight_layout(rect=[0, 0, 1, 0.88])
    fig.savefig(OUT / f"option_{option_id}.png", dpi=180, bbox_inches="tight")
    plt.close(fig)

con.close()
