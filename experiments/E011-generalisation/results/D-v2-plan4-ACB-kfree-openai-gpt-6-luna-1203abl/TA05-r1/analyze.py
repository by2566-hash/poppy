"""Create planned annual crash-severity comparisons for coded SUVs and cars."""

from pathlib import Path
import re

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "out"
YEARS = range(2013, 2026)
VEHICLE_COLUMNS = [f"vehicle_type_code{i}" for i in range(1, 6)]


def normalize(value):
    if pd.isna(value):
        return ""
    return re.sub(r"\s+", " ", str(value).strip()).casefold()


def is_suv(value):
    value = normalize(value)
    return bool(value) and ("suv" in value or "sport utility" in value)


def is_regular_car(value):
    value = normalize(value)
    return bool(value) and (
        "sedan" in value or "passenger car" in value or "passenger vehicle" in value
    )


def make_values(data, outcome_column, metric_name):
    rows = []
    for year in YEARS:
        year_rows = data.loc[data["year"] == year]
        for vehicle_class, membership in (
            ("SUV", "is_suv"),
            ("Regular passenger car", "is_regular_car"),
        ):
            group = year_rows.loc[year_rows[membership]]
            group = group.loc[group[outcome_column].notna()]
            denominator = len(group)
            numerator = int((group[outcome_column] > 0).sum())
            rows.append(
                {
                    "year": year,
                    "vehicle_class": vehicle_class,
                    "metric": metric_name,
                    "numerator_crash_rows": numerator,
                    "denominator_crash_rows": denominator,
                    "share": numerator / denominator if denominator else None,
                    "share_percent": 100 * numerator / denominator if denominator else None,
                }
            )
    return pd.DataFrame(rows)


def save_chart(values, output_path, title, subtitle, y_label):
    fig, ax = plt.subplots(figsize=(10, 5.8), constrained_layout=True)
    colors = {"SUV": "#d97706", "Regular passenger car": "#2563eb"}
    markers = {"SUV": "o", "Regular passenger car": "s"}
    for vehicle_class in ("SUV", "Regular passenger car"):
        series = values.loc[values.vehicle_class == vehicle_class]
        ax.plot(
            series.year,
            series.share_percent,
            marker=markers[vehicle_class],
            markersize=4.5,
            linewidth=2,
            color=colors[vehicle_class],
            label=vehicle_class,
        )
    ax.set_title(title, loc="left", fontsize=13, weight="bold", pad=22)
    ax.text(
        0,
        1.01,
        subtitle,
        transform=ax.transAxes,
        fontsize=8.5,
        color="#4b5563",
        va="bottom",
    )
    ax.set_xlabel("Crash year")
    ax.set_ylabel(y_label)
    ax.set_ylim(bottom=0)
    ax.set_xticks(list(YEARS))
    ax.tick_params(axis="x", rotation=45)
    ax.grid(axis="y", alpha=0.25)
    ax.legend(frameon=False, loc="best")
    fig.savefig(output_path, dpi=180, bbox_inches="tight")
    plt.close(fig)


def main():
    columns = ["crash_date", *VEHICLE_COLUMNS, "number_of_persons_injured", "number_of_persons_killed"]
    query = f"SELECT {', '.join(columns)} FROM read_parquet(?)"
    data = duckdb.connect().execute(query, [str(ROOT / "data" / "crashes.parquet")]).df()
    data["year"] = pd.to_datetime(data.crash_date).dt.year
    data["is_suv"] = data[VEHICLE_COLUMNS].apply(
        lambda row: any(is_suv(value) for value in row), axis=1
    )
    data["is_regular_car"] = data[VEHICLE_COLUMNS].apply(
        lambda row: any(is_regular_car(value) for value in row), axis=1
    )
    data = data.loc[data.year.between(2013, 2025)]

    configurations = [
        (
            1,
            "number_of_persons_injured",
            "Crash with ≥1 person injured",
            "Share of classified SUV- and regular-car-involvement crash rows with ≥1 person injured — NYC, 2013–2025",
            "Conditional on a coded crash; not per-mile risk or causal attribution. A crash can be in both groups.",
            "Crash rows with ≥1 person injured (%)",
        ),
        (
            2,
            "number_of_persons_killed",
            "Crash with ≥1 person killed",
            "Share of classified SUV- and regular-car-involvement crash rows with ≥1 person killed — NYC, 2013–2025",
            "Conditional on a coded crash; not per-mile risk or causal attribution. A crash can be in both groups.",
            "Crash rows with ≥1 person killed (%)",
        ),
    ]
    for option_id, outcome, metric, title, subtitle, y_label in configurations:
        values = make_values(data, outcome, metric)
        values.to_csv(OUT / f"values_{option_id}.csv", index=False)
        save_chart(
            values,
            OUT / f"option_{option_id}.png",
            title,
            subtitle,
            y_label,
        )


if __name__ == "__main__":
    main()
