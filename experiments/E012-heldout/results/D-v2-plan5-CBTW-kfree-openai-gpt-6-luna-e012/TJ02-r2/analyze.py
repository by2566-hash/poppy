import csv
import json

import duckdb
import matplotlib.pyplot as plt
import pandas as pd

SOURCE = "data/crashes.parquet"
YEARS = list(range(2013, 2026))
SPECS = {
    1: {
        "column": None,
        "title": "Police-reported motor vehicle crashes in New York City, 2013–2025",
        "ylabel": "Crash rows",
        "footnote": "All calendar years have full date bounds; crash counts are not dollar costs.",
    },
    2: {
        "column": "number_of_persons_injured",
        "title": "Reported persons injured in NYC police-reported crashes, 2013–2025",
        "ylabel": "Reported persons injured",
        "footnote": "Annual sum; 18 crash rows with unknown injury counts are omitted. Injuries are not dollar costs.",
    },
    3: {
        "column": "number_of_persons_killed",
        "title": "Reported persons killed in NYC police-reported crashes, 2013–2025",
        "ylabel": "Reported persons killed",
        "footnote": "Annual sum; 36 crash rows with unknown death counts are omitted. Deaths are not dollar costs.",
    },
}

for option_id, spec in SPECS.items():
    outcome_col = spec["column"]
    sum_expr = "NULL::BIGINT" if outcome_col is None else f"sum({outcome_col})"
    missing_expr = "0" if outcome_col is None else f"count(*) FILTER (WHERE {outcome_col} IS NULL)"
    rows = duckdb.sql(
        f"""
        SELECT year(crash_date) AS year,
               count(*) AS crash_rows,
               {sum_expr} AS outcome_sum,
               {missing_expr} AS outcome_missing_rows
        FROM read_parquet('{SOURCE}')
        WHERE crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01'
        GROUP BY year ORDER BY year
        """
    ).fetchdf()

    if outcome_col is None:
        rows["metric_value"] = rows["crash_rows"]
    else:
        rows["metric_value"] = rows["outcome_sum"]
    rows = rows.set_index("year").reindex(YEARS).rename_axis("year").reset_index()
    rows["crash_rows"] = rows["crash_rows"].fillna(0).astype("int64")
    rows["outcome_missing_rows"] = rows["outcome_missing_rows"].fillna(0).astype("int64")
    rows["metric_value"] = rows["metric_value"].fillna(0).astype("int64")
    rows[["year", "metric_value", "crash_rows", "outcome_missing_rows"]].to_csv(
        f"out/values_{option_id}.csv", index=False
    )

    fig, ax = plt.subplots(figsize=(10, 5.5))
    ax.plot(rows["year"], rows["metric_value"], marker="o", linewidth=2, color="#176B87")
    ax.set_title(spec["title"], fontsize=13, pad=16)
    ax.set_xlabel("Calendar year")
    ax.set_ylabel(spec["ylabel"])
    ax.set_xticks(YEARS)
    ax.tick_params(axis="x", rotation=45)
    ax.grid(axis="y", alpha=0.25)
    fig.text(0.5, 0.015, spec["footnote"], ha="center", fontsize=8.5)
    fig.tight_layout(rect=(0, 0.06, 1, 1))
    fig.savefig(f"out/option_{option_id}.png", dpi=170, bbox_inches="tight")
    plt.close(fig)
