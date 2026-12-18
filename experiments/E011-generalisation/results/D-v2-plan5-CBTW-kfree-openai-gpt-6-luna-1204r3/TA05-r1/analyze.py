import csv
import re

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


DATA = "./data/crashes.parquet"
TYPE_COLS = [f"vehicle_type_code{i}" for i in range(1, 6)]
SUV_RE = re.compile(r"SUV|SPORT\s*UTILITY|^SUBN$", re.I)
CAR_RE = re.compile(r"SEDAN|COUPE|HATCHBACK|^(?:2\s*DR|4\s*DR)$", re.I)
GROUPS = ["SUV-reported", "Regular-car-reported"]
COLORS = ["#2369a1", "#e38b35"]


def normalize(value):
    return "" if value is None else str(value).strip().upper()


def has_suv(codes):
    return any(SUV_RE.search(normalize(code)) for code in codes)


def has_car(codes):
    return any(CAR_RE.search(normalize(code)) for code in codes)


def collect(outcome_col):
    selected_cols = ["crash_date", *TYPE_COLS, outcome_col]
    query = (
        "SELECT " + ", ".join(selected_cols)
        + f" FROM read_parquet('{DATA}') WHERE crash_date IS NOT NULL"
    )
    return duckdb.query(query).fetchall()


def calculate(metric_id, metric_name, outcome_col, measure_kind):
    data = collect(outcome_col)
    grouped_rows = {group: 0 for group in GROUPS}
    positives = {group: 0 for group in GROUPS}
    totals = {group: 0 for group in GROUPS}

    for row in data:
        codes = row[1:6]
        memberships = (has_suv(codes), has_car(codes))
        value = row[6]
        if not any(memberships) or value is None:
            continue
        for group, included in zip(GROUPS, memberships):
            if not included:
                continue
            grouped_rows[group] += 1
            if measure_kind == "mean":
                totals[group] += int(value)
            elif int(value) > 0:
                positives[group] += 1

    result_rows = []
    for group in GROUPS:
        denominator = grouped_rows[group]
        if measure_kind == "mean":
            numerator = totals[group]
            metric_value = numerator / denominator if denominator else float("nan")
        else:
            numerator = positives[group]
            metric_value = numerator / denominator if denominator else float("nan")
        result_rows.append({
            "group": group,
            "numerator": numerator,
            "denominator": denominator,
            "metric_value": metric_value,
        })

    values = pd.DataFrame(result_rows)
    values.to_csv(f"./out/values_{metric_id}.csv", index=False, float_format="%.10f")

    fig, ax = plt.subplots(figsize=(8.4, 5.2))
    heights = values["metric_value"]
    bars = ax.bar(values["group"], heights, color=COLORS, width=0.58)
    if measure_kind == "share":
        ax.set_ylabel("Share of eligible crash rows (%)")
        ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda value, _: f"{value * 100:.2f}%"))
        labels = [f"{value * 100:.2f}%\n(n={n:,})" for value, n in zip(heights, values["denominator"])]
    elif measure_kind == "mean":
        ax.set_ylabel("Mean injured people per eligible crash")
        labels = [f"{value:.4f}\n(n={n:,})" for value, n in zip(heights, values["denominator"])]
    for bar, label in zip(bars, labels):
        ax.annotate(label, (bar.get_x() + bar.get_width() / 2, bar.get_height()),
                    xytext=(0, 6), textcoords="offset points", ha="center", va="bottom", fontsize=9)
    ax.set_title(metric_name, fontsize=13, pad=15)
    ax.text(
        0.5, 1.015,
        "NYC police-reported crashes, 2012-07-01 to 2026-06-11; both-type crashes appear in both groups",
        transform=ax.transAxes, ha="center", va="bottom", fontsize=9, color="#444444",
    )
    ax.text(
        0.5, -0.19,
        "Limitation: crash outcomes are not attributed to a specific vehicle; no travel-exposure denominator; 2012 and 2026 are partial years.",
        transform=ax.transAxes, ha="center", va="top", fontsize=8.5, color="#444444", wrap=True,
    )
    ax.set_ylim(0, max(heights) * 1.25 if max(heights) > 0 else 1)
    ax.spines[["top", "right"]].set_visible(False)
    ax.grid(axis="y", alpha=0.2)
    ax.set_axisbelow(True)
    fig.tight_layout()
    fig.savefig(f"./out/option_{metric_id}.png", dpi=180, bbox_inches="tight")
    plt.close(fig)
    return values


if __name__ == "__main__":
    calculate(1, "Crashes with ≥1 injured person: share of SUV- and regular-car-reported crashes",
              "number_of_persons_injured", "share")
    calculate(2, "Crashes with ≥1 death: share of SUV- and regular-car-reported crashes",
              "number_of_persons_killed", "share")
    calculate(3, "Mean injured people per SUV- or regular-car-reported crash",
              "number_of_persons_injured", "mean")
