import csv
import re
from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.ticker import PercentFormatter


ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "out"
PARQUET = ROOT / "data" / "crashes.parquet"
VEHICLE_COLS = [f"vehicle_type_code{i}" for i in range(1, 6)]
SUV_RE = re.compile(r"SUV|SPORT\s+UTILITY|STATION\s+WAGON/SPORT\s+UTILITY\s+VEHICLE", re.I)
CAR_RE = re.compile(r"PASSENGER\s+VEHICLE|SEDAN|COUPE|HATCHBACK", re.I)
YEARS = "2013-2025"


def main():
    con = duckdb.connect()
    cols = ["crash_date", "number_of_persons_injured", "number_of_persons_killed", *VEHICLE_COLS]
    sql = (
        f"SELECT {', '.join(cols)} FROM read_parquet(?) "
        "WHERE crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01'"
    )
    df = con.execute(sql, [str(PARQUET)]).fetchdf()

    suv_present = pd.concat(
        [df[col].fillna("").astype(str).str.contains(SUV_RE, na=False) for col in VEHICLE_COLS],
        axis=1,
    ).any(axis=1)
    car_present = pd.concat(
        [df[col].fillna("").astype(str).str.contains(CAR_RE, na=False) for col in VEHICLE_COLS],
        axis=1,
    ).any(axis=1)
    group = pd.Series(pd.NA, index=df.index, dtype="object")
    group.loc[suv_present & ~car_present] = "SUV / station-wagon-coded only"
    group.loc[car_present & ~suv_present] = "Regular passenger-car only"
    df["group"] = group
    df = df[df["group"].notna()].copy()

    specs = [
        {
            "id": 1,
            "outcome": "number_of_persons_injured",
            "metric": "Mean reported persons injured per qualifying crash",
            "chart_title": "Mean reported persons injured per crash\nExclusive SUV-coded vs regular-car crashes, NYC, 2013-2025",
            "chart_type": "bar chart",
            "footnote": "Crash-level counts do not identify which vehicle caused injuries; SUV-coded includes a combined station-wagon/SUV label.",
            "format": "number",
        },
        {
            "id": 2,
            "outcome": "number_of_persons_killed",
            "metric": "Share of qualifying crashes with at least one reported death",
            "chart_title": "Share of crashes with at least one reported death\nExclusive SUV-coded vs regular-car crashes, NYC, 2013-2025",
            "chart_type": "bar chart",
            "footnote": "Crash-level fatality prevalence is not vehicle-specific risk; SUV-coded includes a combined station-wagon/SUV label.",
            "format": "percent",
        },
    ]
    order = ["SUV / station-wagon-coded only", "Regular passenger-car only"]
    display = ["SUV / station-wagon-coded", "Regular passenger-car"]

    for spec in specs:
        outcome = spec["outcome"]
        eligible = df[df[outcome].notna()].copy()
        records = []
        for group_name, label in zip(order, display):
            rows = eligible[eligible["group"] == group_name]
            before_missing = int((df["group"] == group_name).sum())
            if spec["id"] == 1:
                numerator = int(rows[outcome].sum())
                denominator = int(len(rows))
                metric_value = numerator / denominator if denominator else float("nan")
            else:
                numerator = int((rows[outcome] > 0).sum())
                denominator = int(len(rows))
                metric_value = numerator / denominator if denominator else float("nan")
            records.append(
                {
                    "group": label,
                    "metric": spec["metric"],
                    "numerator": numerator,
                    "denominator_crash_rows": denominator,
                    "eligible_crash_rows_before_outcome_missingness": before_missing,
                    "excluded_missing_outcome_rows": before_missing - denominator,
                    "metric_value": metric_value,
                }
            )

        value_path = OUT / f"values_{spec['id']}.csv"
        with value_path.open("w", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=records[0].keys())
            writer.writeheader()
            writer.writerows(records)

        vals = [row["metric_value"] for row in records]
        fig, ax = plt.subplots(figsize=(9.2, 5.8))
        colors = ["#c65533", "#3977a8"]
        bars = ax.bar(display, vals, color=colors, width=0.58)
        ax.set_title(spec["chart_title"], fontsize=15, weight="bold", pad=18)
        ax.set_ylabel(spec["metric"])
        ax.grid(axis="y", alpha=0.25)
        ax.set_axisbelow(True)
        if spec["format"] == "percent":
            ax.yaxis.set_major_formatter(PercentFormatter(1))
            ax.set_ylim(0, max(vals) * 1.28 if max(vals) > 0 else 0.01)
            label_fmt = lambda x: f"{x:.2%}"
        else:
            ax.set_ylim(0, max(vals) * 1.25 if max(vals) > 0 else 1)
            label_fmt = lambda x: f"{x:.3f}"
        for bar, row in zip(bars, records):
            ax.text(
                bar.get_x() + bar.get_width() / 2,
                bar.get_height() + max(vals) * 0.025,
                f"{label_fmt(row['metric_value'])}\n(n={row['denominator_crash_rows']:,} crashes)",
                ha="center",
                va="bottom",
                fontsize=10,
            )
        fig.text(0.5, 0.035, spec["footnote"], ha="center", va="bottom", fontsize=9, color="#444444")
        fig.tight_layout(rect=(0, 0.08, 1, 1))
        fig.savefig(OUT / f"option_{spec['id']}.png", dpi=170, bbox_inches="tight")
        plt.close(fig)


if __name__ == "__main__":
    main()
