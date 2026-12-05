from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


DATA = "data/crashes.parquet"
OUT = Path("out")
FACTOR = "Driver Inattention/Distraction"
FACTOR_MATCH = " OR ".join(
    f"contributing_factor_vehicle_{i} = '{FACTOR}'" for i in range(1, 6)
)
con = duckdb.connect()
df = con.execute(
    f"""
    SELECT year(crash_date) AS year,
           count(*) AS crash_rows,
           count(*) FILTER (WHERE {FACTOR_MATCH}) AS factor_labeled_crashes
    FROM read_parquet('{DATA}')
    WHERE crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01'
    GROUP BY year ORDER BY year
    """
).df()
df["factor_labeled_share"] = df["factor_labeled_crashes"] / df["crash_rows"]
injury_df = con.execute(
    f"""
    SELECT year(crash_date) AS year,
           count(*) FILTER (WHERE ({FACTOR_MATCH})) AS factor_labeled_crashes,
           sum(CASE WHEN ({FACTOR_MATCH}) THEN number_of_persons_injured END) AS reported_injured_persons,
           count(*) FILTER (WHERE ({FACTOR_MATCH}) AND number_of_persons_injured IS NOT NULL) AS injury_count_known_crashes,
           count(*) FILTER (WHERE ({FACTOR_MATCH}) AND number_of_persons_injured IS NULL) AS injury_count_missing_crashes
    FROM read_parquet('{DATA}')
    WHERE crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01'
    GROUP BY year ORDER BY year
    """
).df()

for option_id in (1, 2, 3):
    if option_id == 1:
        values = df[["year", "crash_rows", "factor_labeled_crashes"]]
        values.to_csv(OUT / "values_1.csv", index=False)
        fig, ax = plt.subplots(figsize=(10, 5.6))
        ax.bar(values["year"], values["factor_labeled_crashes"], color="#2E6F95", width=0.72)
        ax.set_ylabel("Crash rows")
        ax.set_title("Annual count of NYC police-reported crashes naming\nDriver Inattention/Distraction (complete years 2013–2025)")
        chart_type = "bar chart"
    elif option_id == 2:
        values = df[["year", "crash_rows", "factor_labeled_crashes", "factor_labeled_share"]]
        values.to_csv(OUT / "values_2.csv", index=False)
        fig, ax = plt.subplots(figsize=(10, 5.6))
        ax.plot(values["year"], values["factor_labeled_share"] * 100, marker="o", linewidth=2.4, color="#9B4F96")
        ax.set_ylabel("Share of all crash rows (%)")
        ax.set_title("Annual share of NYC police-reported crashes naming\nDriver Inattention/Distraction (complete years 2013–2025)")
        chart_type = "line chart"
    else:
        values = injury_df[["year", "factor_labeled_crashes", "reported_injured_persons", "injury_count_known_crashes", "injury_count_missing_crashes"]]
        values.to_csv(OUT / "values_3.csv", index=False)
        fig, ax = plt.subplots(figsize=(10, 5.6))
        ax.plot(values["year"], values["reported_injured_persons"], marker="o", linewidth=2.4, color="#D17A22")
        ax.set_ylabel("Reported persons injured")
        ax.set_title("Annual reported persons injured in NYC police-reported crashes\nnaming Driver Inattention/Distraction (complete years 2013–2025)")
        chart_type = "line chart"

    ax.set_xlabel("Crash year")
    ax.set_xticks(values["year"])
    ax.tick_params(axis="x", rotation=45)
    ax.grid(axis="y", alpha=0.25)
    fig.text(
        0.5,
        0.015,
        "Exact factor label only; attribution is not proof of causation. Separately coded distraction factors are excluded. Partial endpoint years omitted.",
        ha="center",
        fontsize=8.5,
    )
    fig.tight_layout(rect=[0, 0.05, 1, 1])
    fig.savefig(OUT / f"option_{option_id}.png", dpi=180, bbox_inches="tight")
    plt.close(fig)

print("Saved three charts and their plotted annual values.")
