from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(__file__).resolve().parent.parent
OUT = Path(__file__).resolve().parent
DATA = str(ROOT / "data" / "crashes.parquet")
con = duckdb.connect()
source = f"read_parquet('{DATA}')"

specs = {
    1: {
        "metric": "Share of eligible crashes with at least one person injured or killed",
        "predicate": "number_of_persons_injured + number_of_persons_killed > 0",
        "valid": "number_of_persons_injured IS NOT NULL AND number_of_persons_injured >= 0 AND number_of_persons_killed IS NOT NULL AND number_of_persons_killed >= 0",
        "aggregate": "sum(CASE WHEN number_of_persons_injured + number_of_persons_killed > 0 THEN 1 ELSE 0 END)",
        "unit": "% of eligible crash rows",
        "chart_title": "Share of police-reported NYC crashes with ≥1 reported casualty",
        "y_label": "Crashes with ≥1 injury or death (%)",
    },
    2: {
        "metric": "Share of eligible crashes with at least one person killed",
        "predicate": "number_of_persons_killed > 0",
        "valid": "number_of_persons_killed IS NOT NULL AND number_of_persons_killed >= 0",
        "aggregate": "sum(CASE WHEN number_of_persons_killed > 0 THEN 1 ELSE 0 END)",
        "unit": "% of eligible crash rows",
        "chart_title": "Share of police-reported NYC crashes with ≥1 reported death",
        "y_label": "Crashes with ≥1 death (%)",
    },
    3: {
        "metric": "Mean reported persons injured plus killed per eligible crash",
        "predicate": "number_of_persons_injured + number_of_persons_killed",
        "valid": "number_of_persons_injured IS NOT NULL AND number_of_persons_injured >= 0 AND number_of_persons_killed IS NOT NULL AND number_of_persons_killed >= 0",
        "aggregate": "sum(number_of_persons_injured + number_of_persons_killed)",
        "unit": "reported casualties per eligible crash row",
        "chart_title": "Mean reported casualties per police-reported NYC crash",
        "y_label": "Injured + killed persons per crash",
    },
}

for option_id, spec in specs.items():
    sql = f"""
        SELECT year(crash_date) AS year,
               {spec['aggregate']} AS numerator,
               count(*) AS denominator
        FROM {source}
        WHERE crash_date >= DATE '2013-01-01'
          AND crash_date < DATE '2026-01-01'
          AND ({spec['valid']})
        GROUP BY year(crash_date)
        ORDER BY year
    """
    df = con.execute(sql).df()
    if option_id in (1, 2):
        df["metric_value"] = df["numerator"] / df["denominator"] * 100
    else:
        df["metric_value"] = df["numerator"] / df["denominator"]
    df["year"] = df["year"].astype(int)
    df.to_csv(OUT / f"values_{option_id}.csv", index=False, float_format="%.8f")

    fig, ax = plt.subplots(figsize=(10, 5.8))
    ax.plot(df["year"], df["metric_value"], color="#176B87", marker="o", linewidth=2.2, markersize=5)
    ax.set_xticks(df["year"])
    ax.tick_params(axis="x", rotation=45)
    ax.set_xlabel("Calendar year of crash")
    ax.set_ylabel(spec["y_label"])
    ax.set_title(spec["chart_title"] + "\nPolice-reported NYC crashes, one row per crash; annual metric")
    ax.grid(axis="y", color="#d7dde0", linewidth=0.8)
    ax.spines[["top", "right"]].set_visible(False)
    fig.text(
        0.12,
        0.015,
        "2013–2025; requires nonmissing, nonnegative outcome counts. Police reports only; not risk per trip/distance. "
        "Date spans reach both year boundaries, but record completeness is not independently verified.",
        ha="left",
        fontsize=8.5,
        color="#444444",
    )
    fig.tight_layout(rect=(0, 0.07, 1, 1))
    fig.savefig(OUT / f"option_{option_id}.png", dpi=170, bbox_inches="tight")
    plt.close(fig)

print("Saved annual values and charts for options 1-3")
