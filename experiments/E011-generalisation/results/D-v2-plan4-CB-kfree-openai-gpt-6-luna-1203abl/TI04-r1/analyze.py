import csv
from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "out"
DATA = (ROOT / "data" / "crashes.parquet").as_posix().replace("'", "''")
START_YEAR = 2013
END_YEAR = 2025


def check_counts():
    facts = {}
    with (OUT / "check_1.csv").open(encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            facts[row["fact"]] = row["value"]
    return facts


def make_chart(yearly, plan_id, check):
    years = yearly["year"].astype(int)
    fig, ax = plt.subplots(figsize=(12, 6.6), constrained_layout=False)
    fig.subplots_adjust(left=0.09, right=0.98, top=0.86, bottom=0.24)
    if plan_id == 1:
        y = yearly["persons_killed"]
        ax.plot(years, y, marker="o", linewidth=2.4, color="#1f77b4")
        ax.set_ylabel("Persons reported killed (annual count)")
        title = "Annual persons reported killed in police-reported NYC crashes"
        metric_note = "Metric: sum of number_of_persons_killed; crashes with missing values excluded."
    else:
        y = yearly["persons_killed_per_1000_crashes"]
        ax.plot(years, y, marker="o", linewidth=2.4, color="#b04a3a")
        ax.set_ylabel("Persons killed per 1,000 eligible crash rows")
        title = "Reported crash deaths per 1,000 police-reported NYC crashes"
        metric_note = "Metric: annual reported deaths ÷ crashes with a recorded persons-killed count × 1,000."

    ax.set_title(title, fontsize=14, pad=20)
    ax.text(
        0.5,
        1.015,
        "Population: police-reported motor vehicle crashes with recorded total persons killed, 2013–2025",
        transform=ax.transAxes,
        ha="center",
        va="bottom",
        fontsize=9.5,
    )
    ax.set_xticks(years)
    ax.set_xticklabels(years, rotation=45)
    ax.grid(axis="y", alpha=0.28)
    ax.spines[["top", "right"]].set_visible(False)
    fig.text(
        0.01,
        0.025,
        metric_note
        + "\nDescriptive trend only; this file cannot identify Vision Zero's causal effect. "
        + "2013 is the only complete pre-launch year in the available comparison window.",
        ha="left",
        va="bottom",
        fontsize=8.5,
        wrap=True,
    )
    fig.savefig(OUT / f"option_{plan_id}.png", dpi=180, bbox_inches="tight")
    plt.close(fig)


def main():
    con = duckdb.connect()
    query = f"""
        SELECT year(crash_date)::INTEGER AS year,
               count(*)::BIGINT AS crash_rows_before_outcome_filter,
               count(*) FILTER (WHERE number_of_persons_killed IS NULL)::BIGINT AS rows_excluded_missing_persons_killed,
               count(*) FILTER (WHERE number_of_persons_killed IS NOT NULL)::BIGINT AS eligible_crash_rows,
               sum(number_of_persons_killed)::BIGINT AS persons_killed
        FROM read_parquet('{DATA}')
        WHERE crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01'
        GROUP BY year
        ORDER BY year
    """
    yearly = con.execute(query).df()
    con.close()
    expected_years = list(range(START_YEAR, END_YEAR + 1))
    yearly = yearly.set_index("year").reindex(expected_years).rename_axis("year").reset_index()
    count_columns = [
        "crash_rows_before_outcome_filter",
        "rows_excluded_missing_persons_killed",
        "eligible_crash_rows",
        "persons_killed",
    ]
    if yearly[count_columns].isna().any().any():
        raise ValueError("Unexpected year without a grouped result in the final plan.")
    yearly[count_columns] = yearly[count_columns].astype("int64")
    yearly["persons_killed_per_1000_crashes"] = (
        1000 * yearly["persons_killed"] / yearly["eligible_crash_rows"]
    )

    checked = check_counts()
    for row in yearly.itertuples(index=False):
        year = row.year
        if int(checked[f"{year}_crash_rows_before_outcome_filter"]) != row.crash_rows_before_outcome_filter:
            raise ValueError(f"Crash-row count for {year} does not match the data check.")
        if int(checked[f"{year}_rows_missing_number_of_persons_killed"]) != row.rows_excluded_missing_persons_killed:
            raise ValueError(f"Missing-outcome count for {year} does not match the data check.")
        if int(checked[f"{year}_eligible_rows_after_outcome_filter"]) != row.eligible_crash_rows:
            raise ValueError(f"Eligible-row count for {year} does not match the data check.")

    columns = [
        "year",
        "crash_rows_before_outcome_filter",
        "rows_excluded_missing_persons_killed",
        "eligible_crash_rows",
        "persons_killed",
        "persons_killed_per_1000_crashes",
    ]
    for plan_id in (1, 2):
        yearly[columns].to_csv(OUT / f"values_{plan_id}.csv", index=False, float_format="%.6f")
        make_chart(yearly, plan_id, checked)


if __name__ == "__main__":
    main()
