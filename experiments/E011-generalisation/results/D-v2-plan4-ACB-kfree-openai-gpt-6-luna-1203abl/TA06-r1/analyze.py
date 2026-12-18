import json
from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "out"
DATA = str(ROOT / "data" / "crashes.parquet")
YEARS = range(2013, 2026)
con = duckdb.connect()

# This query follows both final plans: complete years only, the two requested
# boroughs, and rows with both motorist outcome fields available.
base = con.execute(
    f"""
    SELECT year(crash_date) AS year,
           CASE upper(trim(borough)) WHEN 'BRONX' THEN 'Bronx' ELSE 'Manhattan' END AS borough,
           count(*) AS eligible_crashes,
           sum(number_of_motorist_injured) AS motorist_injuries,
           sum(number_of_motorist_killed) AS motorist_deaths,
           count(*) FILTER (WHERE number_of_motorist_injured > 0
                             OR number_of_motorist_killed > 0) AS crashes_with_any_motorist_harm
    FROM read_parquet('{DATA}')
    WHERE year(crash_date) BETWEEN 2013 AND 2025
      AND upper(trim(borough)) IN ('BRONX', 'MANHATTAN')
      AND number_of_motorist_injured IS NOT NULL
      AND number_of_motorist_killed IS NOT NULL
    GROUP BY year, borough
    ORDER BY year, borough
    """
).df()
base["motorist_casualties"] = base["motorist_injuries"] + base["motorist_deaths"]
base["motorist_casualties_per_1000_crashes"] = (
    base["motorist_casualties"] / base["eligible_crashes"] * 1000
)
base["crashes_with_harm_percent"] = (
    base["crashes_with_any_motorist_harm"] / base["eligible_crashes"] * 100
)

colors = {"Bronx": "#c0392b", "Manhattan": "#2463a6"}
for option_id, metric, column, ylabel, title in [
    (1, "motorist casualties per 1,000 crashes", "motorist_casualties_per_1000_crashes",
     "Motorist casualties per 1,000 crashes", "Motorist casualty burden per 1,000 police-reported crashes — Bronx and Manhattan"),
    (2, "percent of crashes with any recorded motorist injury or death", "crashes_with_harm_percent",
     "Crashes with motorist injury or death (%)", "Percent of police-reported crashes with motorist harm — Bronx and Manhattan"),
]:
    plan = json.loads((OUT / f"plan_{option_id}.json").read_text())["final_plan"]
    assert metric in plan["metric"]
    if option_id == 1:
        out = base[["year", "borough", "eligible_crashes", "motorist_injuries", "motorist_deaths", "motorist_casualties", column]].copy()
    else:
        out = base[["year", "borough", "eligible_crashes", "crashes_with_any_motorist_harm", column]].copy()
    out.to_csv(OUT / f"values_{option_id}.csv", index=False, float_format="%.6f")

    fig, ax = plt.subplots(figsize=(10.5, 5.8))
    for borough in ("Bronx", "Manhattan"):
        part = out[out["borough"] == borough]
        ax.plot(part["year"], part[column], marker="o", linewidth=2.3,
                markersize=4.5, color=colors[borough], label=borough)
    ax.set_title(title, fontsize=13, pad=14)
    ax.text(0.5, 1.005,
            "Complete years 2013–2025; motorist can include non-driver occupants; no driver-exposure denominator",
            transform=ax.transAxes, ha="center", va="bottom", fontsize=9, color="#444444")
    ax.set_xlabel("Crash year")
    ax.set_ylabel(ylabel)
    ax.set_xticks(list(YEARS))
    ax.tick_params(axis="x", rotation=45)
    ax.grid(axis="y", alpha=0.25)
    ax.legend(frameon=False)
    fig.text(0.5, 0.015,
             "2012 and 2026 are partial and omitted; 30.94% of crash rows in 2013–2025 have missing/invalid borough and are excluded.",
             ha="center", fontsize=8, color="#555555")
    fig.tight_layout(rect=(0, 0.055, 1, 0.94))
    fig.savefig(OUT / f"option_{option_id}.png", dpi=180, bbox_inches="tight")
    plt.close(fig)
