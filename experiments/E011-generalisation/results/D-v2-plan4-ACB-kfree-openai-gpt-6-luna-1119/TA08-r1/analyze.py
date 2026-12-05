import json
from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


DATA = "data/crashes.parquet"
OUT = Path("out")
SEASONS = ["Winter", "Spring", "Summer", "Fall"]
OUTCOMES = {
    1: ("number_of_persons_injured", "injured"),
    2: ("number_of_persons_killed", "killed"),
    3: ("number_of_persons_injured", "injured"),
}
SEASON_CASE = """
CASE
  WHEN EXTRACT(MONTH FROM crash_date) IN (12, 1, 2) THEN 'Winter'
  WHEN EXTRACT(MONTH FROM crash_date) IN (3, 4, 5) THEN 'Spring'
  WHEN EXTRACT(MONTH FROM crash_date) IN (6, 7, 8) THEN 'Summer'
  ELSE 'Fall'
END
"""

con = duckdb.connect()
for option_id, (outcome, outcome_label) in OUTCOMES.items():
    with (OUT / f"plan_{option_id}.json").open() as stream:
        plan = json.load(stream)["final_plan"]
    first_year, last_year = map(int, plan["years"].split()[0].split("-"))
    result = con.execute(
        f"""
        SELECT {SEASON_CASE} AS season,
               SUM({outcome}) AS outcome_total,
               COUNT(*) AS crash_rows
        FROM read_parquet('{DATA}')
        WHERE EXTRACT(YEAR FROM crash_date) BETWEEN {first_year} AND {last_year}
          AND crash_date IS NOT NULL
          AND {outcome} IS NOT NULL
        GROUP BY season
        """
    ).df()
    result["season"] = pd.Categorical(result["season"], categories=SEASONS, ordered=True)
    result = result.sort_values("season").reset_index(drop=True)
    if option_id == 3:
        result["metric_value"] = result["outcome_total"] / result["crash_rows"]
        metric_label = "Mean reported persons injured per crash"
        title = "Mean reported persons injured per crash by season\nEligible NYC police-reported crashes, 2013–2025"
        limitation = "Partial boundary years excluded; exposure is not measured; 18 crashes with unknown injury counts excluded."
        y_label = "Reported injured persons per crash"
    else:
        result["metric_value"] = result["outcome_total"]
        metric_label = f"Total reported persons {outcome_label}"
        title = f"Total reported persons {outcome_label} by season\nEligible NYC police-reported crashes, 2013–2025"
        missing_count = 18 if option_id == 1 else 36
        outcome_name = "injury" if option_id == 1 else "death"
        limitation = f"Partial boundary years excluded; exposure is not measured; {missing_count} crashes with unknown {outcome_name} counts excluded."
        y_label = f"Reported persons {outcome_label}"

    result["season"] = result["season"].astype(str)
    result.to_csv(OUT / f"values_{option_id}.csv", index=False)

    fig, ax = plt.subplots(figsize=(8, 5))
    bars = ax.bar(result["season"], result["metric_value"], color=["#8da0cb", "#66c2a5", "#fc8d62", "#a6d854"])
    ax.set_title(title, fontsize=13, pad=16)
    ax.set_ylabel(y_label)
    ax.set_xlabel("Meteorological season (winter=Dec–Feb; spring=Mar–May; summer=Jun–Aug; fall=Sep–Nov)")
    ax.grid(axis="y", alpha=0.25)
    ax.set_axisbelow(True)
    ax.bar_label(bars, fmt="%.2f" if option_id == 3 else "%.0f", padding=3)
    fig.text(0.5, 0.015, limitation, ha="center", fontsize=8, wrap=True)
    fig.tight_layout(rect=(0, 0.07, 1, 1))
    fig.savefig(OUT / f"option_{option_id}.png", dpi=160)
    plt.close(fig)
