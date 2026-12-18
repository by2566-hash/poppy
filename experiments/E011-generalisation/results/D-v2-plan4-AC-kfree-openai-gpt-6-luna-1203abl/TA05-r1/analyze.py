import csv
from pathlib import Path

import duckdb
import matplotlib.pyplot as plt


OUT = Path("out")
DATA = Path("data/crashes.parquet")
TYPE_FIELDS = ", ".join(f"vehicle_type_code{i}" for i in range(1, 6))
CONDITIONS = {
    1: ("number_of_persons_injured", "persons injured"),
    2: ("number_of_persons_killed", "persons killed"),
}


def analyze(option_id, outcome_column, outcome_label):
    con = duckdb.connect()
    sql = f"""
        WITH base AS (
            SELECT
                "{outcome_column}" AS outcome,
                [{TYPE_FIELDS}] AS vehicle_types
            FROM read_parquet('{DATA.as_posix()}')
            WHERE crash_date >= DATE '2013-01-01'
              AND crash_date < DATE '2026-01-01'
              AND "{outcome_column}" IS NOT NULL
        ), classified AS (
            SELECT
                outcome,
                list_has_any(list_transform(vehicle_types, v ->
                    regexp_matches(upper(trim(coalesce(v, ''))), '(SUV|SPORT UTILITY|SUBN|SUBURBAN|SURBURBAN)')
                ), [true]) AS suv,
                list_has_any(list_transform(vehicle_types, v ->
                    regexp_matches(upper(trim(coalesce(v, ''))), '(^CAR$|PASSENGER VEHICLE|SEDAN|COUPE|CONVERTIBLE|SMART CAR)')
                ), [true]) AS regular_car
            FROM base
        ), grouped AS (
            SELECT 'SUV-involving crashes' AS crash_group, outcome
            FROM classified WHERE suv
            UNION ALL
            SELECT 'Regular-car-involving crashes' AS crash_group, outcome
            FROM classified WHERE regular_car
        )
        SELECT crash_group, COUNT(*) AS crash_count, AVG(outcome) AS mean_outcome
        FROM grouped
        GROUP BY crash_group
        ORDER BY CASE crash_group
            WHEN 'SUV-involving crashes' THEN 1 ELSE 2 END
    """
    rows = con.execute(sql).fetchall()
    con.close()

    labels = [row[0] for row in rows]
    counts = [row[1] for row in rows]
    means = [float(row[2]) for row in rows]
    metric_column = f"mean_{outcome_column}_per_crash"
    with (OUT / f"values_{option_id}.csv").open("w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["crash_group", metric_column, "crashes_in_denominator"])
        for label, mean, count in zip(labels, means, counts):
            writer.writerow([label, f"{mean:.10f}", count])

    fig, ax = plt.subplots(figsize=(9, 5.5))
    colors = ["#286090", "#d27b27"]
    bars = ax.bar(labels, means, color=colors, width=0.58)
    ax.set_ylabel(f"Mean {outcome_label} per crash")
    ax.set_title(
        f"Mean {outcome_label} per crash involving an SUV or regular passenger car\n"
        "NYC police-reported crashes, complete calendar years 2013–2025",
        fontsize=13,
        pad=15,
    )
    ax.grid(axis="y", alpha=0.25)
    ax.set_axisbelow(True)
    ax.spines[["top", "right"]].set_visible(False)
    top = max(means) if means else 0
    ax.set_ylim(0, top * 1.22 if top > 0 else 1)
    for bar, mean, count in zip(bars, means, counts):
        ax.annotate(
            f"{mean:.4f}\nn={count:,}",
            (bar.get_x() + bar.get_width() / 2, bar.get_height()),
            xytext=(0, 6),
            textcoords="offset points",
            ha="center",
            va="bottom",
            fontsize=9,
        )
    fig.text(
        0.5,
        0.02,
        "Crash-level outcomes are not attributable to a specific vehicle; crash groups can overlap; no driving-exposure denominator.",
        ha="center",
        fontsize=8,
        color="#444444",
    )
    fig.tight_layout(rect=(0, 0.06, 1, 1))
    fig.savefig(OUT / f"option_{option_id}.png", dpi=180, bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    for option_id, (column, label) in CONDITIONS.items():
        analyze(option_id, column, label)
