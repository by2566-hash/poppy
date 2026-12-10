import json
from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "out"
parquet_path = str(ROOT / "data/crashes.parquet").replace("'", "''")
con = duckdb.connect()
con.execute(f"CREATE VIEW crashes AS SELECT * FROM read_parquet('{parquet_path}')")

season_case = """CASE
    WHEN month(crash_date) IN (12, 1, 2) THEN 'Winter'
    WHEN month(crash_date) IN (3, 4, 5) THEN 'Spring'
    WHEN month(crash_date) IN (6, 7, 8) THEN 'Summer'
    ELSE 'Fall'
END"""
season_order = ["Winter", "Spring", "Summer", "Fall"]

for option_id in (1, 2, 3):
    plan = json.loads((OUT / f"plan_{option_id}.json").read_text())["final_plan"]
    outcomes_sql = (
        "sum(number_of_persons_injured) AS persons_injured, "
        "sum(number_of_persons_killed) AS persons_killed, "
        "sum(number_of_persons_injured + number_of_persons_killed) AS reported_casualties"
        if option_id in (1, 2)
        else "sum(CASE WHEN number_of_persons_killed > 0 THEN 1 ELSE 0 END) AS fatal_crashes"
    )
    query = f"""SELECT {season_case} AS season,
                      count(*) AS retained_crashes,
                      {outcomes_sql}
               FROM crashes
               WHERE year(crash_date) BETWEEN 2013 AND 2025
                 AND number_of_persons_killed IS NOT NULL
                 {"AND number_of_persons_injured IS NOT NULL" if option_id in (1, 2) else ""}
               GROUP BY season"""
    df = con.execute(query).df()
    df["season"] = pd.Categorical(df["season"], categories=season_order, ordered=True)
    df = df.sort_values("season").reset_index(drop=True)
    if option_id == 1:
        df["metric_value"] = df["reported_casualties"]
        y_label = "Reported injured + killed persons (count)"
        title_metric = "Reported casualty total"
        number_format = lambda value: f"{int(value):,}"
    elif option_id == 2:
        df["metric_value"] = df["reported_casualties"] / df["retained_crashes"]
        y_label = "Reported injured + killed persons per crash"
        title_metric = "Reported casualties per crash"
        number_format = lambda value: f"{value:.3f}"
    else:
        df["metric_value"] = 100 * df["fatal_crashes"] / df["retained_crashes"]
        y_label = "Crashes with at least one reported death (%)"
        title_metric = "Fatal-crash share"
        number_format = lambda value: f"{value:.2f}%"
    population_title = (
        "NYC police-reported crashes with known injury and death counts, 2013–2025"
        if option_id in (1, 2)
        else "NYC police-reported crashes with known death counts, 2013–2025"
    )

    df.to_csv(OUT / f"values_{option_id}.csv", index=False)

    fig, ax = plt.subplots(figsize=(9, 5.5))
    bars = ax.bar(df["season"].astype(str), df["metric_value"], color=["#6b8eaa", "#6b8eaa", "#d98246", "#6b8eaa"])
    ax.set_title(f"{title_metric} by meteorological season\n{population_title}", fontsize=14, pad=14)
    ax.set_xlabel("Season (winter=Dec–Feb, spring=Mar–May, summer=Jun–Aug, fall=Sep–Nov)")
    ax.set_ylabel(y_label)
    ax.grid(axis="y", alpha=0.25)
    ax.set_axisbelow(True)
    for bar, value in zip(bars, df["metric_value"]):
        ax.annotate(number_format(value), (bar.get_x() + bar.get_width() / 2, bar.get_height()),
                    xytext=(0, 4), textcoords="offset points", ha="center", va="bottom", fontsize=9)
    missing_note = "42 crashes missing a summed injury/death outcome" if option_id in (1, 2) else "36 crashes missing a death count"
    fig.text(0.01, 0.01, f"Limitation: reported crashes only; no travel/exposure denominator. "
             f"2012 and 2026 partial boundary years and {missing_note} are excluded.",
             ha="left", fontsize=8, wrap=True)
    fig.tight_layout(rect=(0, 0.08, 1, 1))
    fig.savefig(OUT / f"option_{option_id}.png", dpi=160, bbox_inches="tight")
    plt.close(fig)
