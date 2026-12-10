from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


DATA = Path("data/crashes.parquet")
OUT = Path("out")
VEHICLE_COLS = [f"vehicle_type_code{i}" for i in range(1, 6)]
truck_expr = " OR ".join(f"upper(trim(coalesce({c}, ''))) LIKE '%TRUCK%'" for c in VEHICLE_COLS)
con = duckdb.connect()
con.execute(
    "CREATE VIEW crashes AS SELECT crash_date, number_of_persons_killed, "
    + ", ".join(VEHICLE_COLS)
    + f" FROM read_parquet('{DATA.as_posix()}')"
)

base = con.execute(
    f"""
    SELECT year(crash_date) AS year,
           count(*) AS truck_crashes_known_killed,
           count(*) FILTER (WHERE number_of_persons_killed >= 1) AS fatal_truck_crashes,
           sum(number_of_persons_killed) AS persons_killed
    FROM crashes
    WHERE crash_date >= DATE '2013-01-01'
      AND crash_date < DATE '2026-01-01'
      AND ({truck_expr})
      AND number_of_persons_killed IS NOT NULL
    GROUP BY year
    ORDER BY year
    """
).df()

all_years = pd.DataFrame({"year": list(range(2013, 2026))})
base = all_years.merge(base, on="year", how="left").fillna(0)
base["fatal_truck_crashes"] = base["fatal_truck_crashes"].astype(int)
base["truck_crashes_known_killed"] = base["truck_crashes_known_killed"].astype(int)
base["persons_killed"] = base["persons_killed"].astype(int)

specs = {
    1: {
        "metric": "Annual fatal truck-labeled crashes",
        "population": "Police-reported NYC crashes with at least one vehicle-type label containing TRUCK",
        "value_column": "fatal_truck_crashes",
        "unit": "Fatal crashes",
        "title": "Annual count of fatal crashes involving a TRUCK-labeled vehicle",
        "footnote": "2013–2025 complete observed calendar years; literal TRUCK label only; reported counts are not exposure-adjusted and do not imply causation.",
    },
    2: {
        "metric": "Annual persons killed in truck-labeled crashes",
        "population": "Police-reported NYC crashes with at least one vehicle-type label containing TRUCK",
        "value_column": "persons_killed",
        "unit": "Persons killed",
        "title": "Annual persons killed in crashes involving a TRUCK-labeled vehicle",
        "footnote": "2013–2025 complete observed calendar years; literal TRUCK label only; deaths are not attributed to the truck and are not exposure-adjusted.",
    },
    3: {
        "metric": "Annual share of truck-labeled crashes that were fatal",
        "population": "Police-reported NYC crashes with at least one vehicle-type label containing TRUCK and a known persons-killed value",
        "value_column": "fatal_share_pct",
        "unit": "Percent of truck-labeled crashes",
        "title": "Annual percentage of TRUCK-labeled crashes that were fatal",
        "footnote": "2013–2025 complete observed calendar years; literal TRUCK label only; not a per-mile/trip risk or a measure of truck causation.",
    },
}

for option_id, spec in specs.items():
    data = base.copy()
    if option_id == 3:
        data["fatal_share_pct"] = 100 * data["fatal_truck_crashes"] / data["truck_crashes_known_killed"]
    data["metric_value"] = data[spec["value_column"]]
    if option_id == 1:
        data[["year", "metric_value", "fatal_truck_crashes", "truck_crashes_known_killed"]].to_csv(OUT / f"values_{option_id}.csv", index=False)
    elif option_id == 2:
        data[["year", "metric_value", "persons_killed", "truck_crashes_known_killed"]].to_csv(OUT / f"values_{option_id}.csv", index=False)
    else:
        data[["year", "metric_value", "fatal_share_pct", "fatal_truck_crashes", "truck_crashes_known_killed"]].to_csv(OUT / f"values_{option_id}.csv", index=False)

    fig, ax = plt.subplots(figsize=(10.5, 5.6))
    ax.plot(data["year"], data["metric_value"], marker="o", linewidth=2.1, color="#215a8e")
    ax.set_title(f"{spec['title']}\nPopulation: {spec['population']}", fontsize=11, pad=14)
    ax.set_xlabel("Crash year")
    ax.set_ylabel("Percent of truck-labeled crashes" if option_id == 3 else spec["unit"])
    ax.set_xticks(data["year"])
    ax.tick_params(axis="x", rotation=45)
    ax.grid(axis="y", alpha=0.25)
    fig.text(0.5, 0.015, spec["footnote"], ha="center", va="bottom", fontsize=8.5, wrap=True)
    fig.tight_layout(rect=(0, 0.065, 1, 1))
    fig.savefig(OUT / f"option_{option_id}.png", dpi=160, bbox_inches="tight")
    plt.close(fig)
