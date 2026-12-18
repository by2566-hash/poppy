import json
from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "out"
PARQUET = ROOT / "data" / "crashes.parquet"
TYPE_COLUMNS = [f"vehicle_type_code{i}" for i in range(1, 6)]
METRICS = {
    1: {
        "outcome": "number_of_persons_injured",
        "kind": "positive_share",
        "title": "Crashes with at least one person injured",
        "y_label": "Crashes with injury (%)",
        "subtitle": "Police-reported NYC crashes, 2013–2025; not exposure-adjusted; mixed-class crashes omitted",
        "unit": "percent",
    },
    2: {
        "outcome": "number_of_persons_injured",
        "kind": "mean",
        "title": "Mean number of people injured per crash",
        "y_label": "Injured people per crash",
        "subtitle": "Police-reported NYC crashes, 2013–2025; not exposure-adjusted; mixed-class crashes omitted",
        "unit": "people per crash",
    },
    3: {
        "outcome": "number_of_persons_killed",
        "kind": "positive_share",
        "title": "Crashes with at least one person killed",
        "y_label": "Crashes with a death (%)",
        "subtitle": "Police-reported NYC crashes, 2013–2025; not exposure-adjusted; mixed-class crashes omitted",
        "unit": "percent",
    },
}


def classify_rows(df):
    values = df[TYPE_COLUMNS].fillna("").astype(str).apply(lambda col: col.str.strip().str.upper())
    suv = values.apply(lambda col: col.str.contains(r"SUV|SPORT\s+UTILITY", regex=True), axis=0).any(axis=1)
    car = values.apply(lambda col: col.str.contains(r"SEDAN|PASSENGER\s+VEHICLE", regex=True), axis=0).any(axis=1)
    df["vehicle_group"] = "neither recognized"
    df.loc[suv & ~car, "vehicle_group"] = "SUV-coded crashes"
    df.loc[car & ~suv, "vehicle_group"] = "Regular-car-coded crashes"
    df.loc[suv & car, "vehicle_group"] = "mixed SUV/car"
    return df


def analyze(plan_id, config, con):
    plan = json.loads((OUT / f"plan_{plan_id}.json").read_text())["final_plan"]
    outcome = config["outcome"]
    columns = ["crash_date", *TYPE_COLUMNS, outcome]
    df = con.execute(f"SELECT {', '.join(columns)} FROM read_parquet(?)", [str(PARQUET)]).fetchdf()
    df["crash_date"] = pd.to_datetime(df["crash_date"])
    df = df[df["crash_date"].dt.year.between(2013, 2025)].copy()
    df["year"] = df["crash_date"].dt.year
    df = classify_rows(df)
    df = df[df["vehicle_group"].isin(["SUV-coded crashes", "Regular-car-coded crashes"])].copy()
    df = df[df[outcome].notna()].copy()

    rows = []
    for (year, group), chunk in df.groupby(["year", "vehicle_group"], sort=True):
        denominator = len(chunk)
        if config["kind"] == "positive_share":
            numerator = int((chunk[outcome] > 0).sum())
            value = numerator / denominator * 100
        else:
            numerator = float(chunk[outcome].sum())
            value = numerator / denominator
        rows.append({
            "year": int(year),
            "vehicle_group": group,
            "numerator": numerator,
            "denominator_crashes": denominator,
            "metric_value": value,
            "unit": config["unit"],
        })
    values = pd.DataFrame(rows)
    values.to_csv(OUT / f"values_{plan_id}.csv", index=False, float_format="%.10g")

    fig, ax = plt.subplots(figsize=(10.5, 6.3))
    colors = {"SUV-coded crashes": "#c4512d", "Regular-car-coded crashes": "#276b9a"}
    for group in ["SUV-coded crashes", "Regular-car-coded crashes"]:
        subset = values[values["vehicle_group"] == group].sort_values("year")
        ax.plot(subset["year"], subset["metric_value"], marker="o", linewidth=2.2,
                markersize=4.5, color=colors[group], label=group)
    ax.set_title(f"{config['title']}\nby SUV-coded vs regular-car-coded crash population", fontsize=14, pad=20)
    ax.text(0.5, 1.015, config["subtitle"], transform=ax.transAxes,
            ha="center", va="bottom", fontsize=9, color="#555555")
    ax.set_xlabel("Crash year")
    ax.set_ylabel(config["y_label"])
    ax.set_xticks(list(range(2013, 2026, 1)))
    ax.tick_params(axis="x", rotation=45)
    ax.grid(axis="y", alpha=0.25)
    ax.legend(frameon=False)
    ax.spines[["top", "right"]].set_visible(False)
    fig.text(0.5, 0.015,
             "Vehicle classes use listed type-code text; this is a crash-level comparison, not vehicle-specific attribution or per-mile risk.",
             ha="center", fontsize=8.5, color="#555555")
    fig.tight_layout(rect=(0, 0.045, 1, 0.92))
    fig.savefig(OUT / f"option_{plan_id}.png", dpi=180, bbox_inches="tight")
    plt.close(fig)
    return values, plan


def main():
    con = duckdb.connect()
    for plan_id, config in METRICS.items():
        analyze(plan_id, config, con)
    con.close()


if __name__ == "__main__":
    main()
