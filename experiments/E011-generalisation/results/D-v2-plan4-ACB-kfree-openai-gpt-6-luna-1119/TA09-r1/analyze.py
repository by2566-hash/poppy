import json
from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


OUT = Path("out")
VEHICLE_COLUMNS = [f"vehicle_type_code{i}" for i in range(1, 6)]
UNKNOWN = {
    "", "unknown", "unk", "unspecified", "not specified", "not reported",
    "not provided", "not known", "n/a", "na", "none", "null", "missing",
    "no data", "undetermined",
}

frame = duckdb.sql(
    "SELECT crash_date, " + ", ".join(VEHICLE_COLUMNS) +
    " FROM read_parquet('data/crashes.parquet')"
).df()
frame["year"] = pd.to_datetime(frame["crash_date"]).dt.year
frame = frame.loc[frame["year"].between(2013, 2025)].copy()


def recorded(value):
    return pd.notna(value) and str(value).strip().casefold() not in UNKNOWN


valid = frame[VEHICLE_COLUMNS].apply(lambda col: col.map(recorded))
frame["recorded_vehicle_type_count"] = valid.sum(axis=1)
frame["has_multiple_recorded_vehicle_types"] = frame["recorded_vehicle_type_count"].ge(2)

for plan_id in (1, 2):
    with (OUT / f"plan_{plan_id}.json").open() as handle:
        plan = json.load(handle)["final_plan"]
    rows = []
    for year, group in frame.groupby("year", sort=True):
        population = group if plan_id == 1 else group.loc[group["recorded_vehicle_type_count"].ge(1)]
        multi_count = int(population["has_multiple_recorded_vehicle_types"].sum())
        denominator = int(len(population))
        row = {
            "year": int(year),
            "denominator_crash_rows": denominator,
            "crashes_with_at_least_2_recorded_vehicle_types": multi_count,
        }
        if plan_id == 1:
            row["metric_crash_count"] = multi_count
        else:
            row["metric_percent"] = 100 * multi_count / denominator
        rows.append(row)

    values = pd.DataFrame(rows)
    values.to_csv(OUT / f"values_{plan_id}.csv", index=False)

    fig, ax = plt.subplots(figsize=(10, 5.8))
    if plan_id == 1:
        ax.plot(values["year"], values["metric_crash_count"], marker="o", linewidth=2.2, color="#176B87")
        ax.set_ylabel("Crash rows")
        metric_title = "Annual count of crashes with ≥2 recorded vehicle types"
        population_title = "All police-reported NYC crash rows"
        subtitle = "Full calendar years 2013–2025; vehicle-type slots are an incomplete proxy for vehicle count."
    else:
        ax.plot(values["year"], values["metric_percent"], marker="o", linewidth=2.2, color="#B04A5A")
        ax.set_ylabel("Percent of eligible crash rows")
        metric_title = "Annual share of crashes with ≥2 recorded vehicle types"
        population_title = "NYC police-reported crashes with at least one recorded vehicle type"
        subtitle = "Full calendar years 2013–2025; vehicle-type slots are an incomplete proxy for vehicle count."
    ax.set_title(f"{metric_title}\n{population_title}\n{subtitle}", fontsize=12, loc="left", pad=14)
    ax.set_xlabel("Crash year")
    ax.set_xticks(values["year"].tolist())
    ax.tick_params(axis="x", rotation=45)
    ax.grid(axis="y", alpha=0.25)
    fig.tight_layout()
    fig.savefig(OUT / f"option_{plan_id}.png", dpi=180, bbox_inches="tight")
    plt.close(fig)
