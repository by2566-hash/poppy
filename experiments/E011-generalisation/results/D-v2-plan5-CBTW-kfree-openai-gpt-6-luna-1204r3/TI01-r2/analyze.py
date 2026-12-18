from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "out"
PARQUET = ROOT / "data" / "crashes.parquet"
YEARS = list(range(2013, 2026))
VEHICLES = [f"vehicle_type_code{i}" for i in range(1, 6)]
CAR_PATTERN = "PASSENGER VEHICLE|SEDAN|STATION WAGON|SPORT UTILITY|SUV"


def main():
    con = duckdb.connect()
    con.execute(f"CREATE VIEW crashes AS SELECT * FROM read_parquet('{PARQUET.as_posix()}')")
    taxi_conditions = [f"upper(trim(cast({c} AS VARCHAR))) = 'TAXI'" for c in VEHICLES]
    car_conditions = [
        f"regexp_matches(upper(trim(cast({c} AS VARCHAR))), '{CAR_PATTERN}')" for c in VEHICLES
    ]
    taxi = " OR ".join(taxi_conditions)
    car = " OR ".join(car_conditions)
    query = f"""
        WITH selected AS (
            SELECT
                year(crash_date)::INTEGER AS year,
                ({taxi}) AS taxi_group,
                ({car}) AS car_group,
                number_of_persons_injured::BIGINT AS injured,
                number_of_persons_killed::BIGINT AS killed
            FROM crashes
            WHERE year(crash_date) BETWEEN 2013 AND 2025
        ),
        long AS (
            SELECT year, 'Taxi-coded crash' AS vehicle_group, injured, killed
            FROM selected WHERE taxi_group
            UNION ALL
            SELECT year, 'Passenger-car-proxy-coded crash' AS vehicle_group, injured, killed
            FROM selected WHERE car_group
        )
        SELECT
            year,
            vehicle_group,
            count(*) FILTER (WHERE injured IS NOT NULL AND killed IS NOT NULL) AS crashes_with_complete_outcomes,
            sum(injured + killed) FILTER (WHERE injured IS NOT NULL AND killed IS NOT NULL) AS recorded_casualties,
            count(*) FILTER (WHERE injured IS NOT NULL AND killed IS NOT NULL AND injured + killed > 0) AS crashes_with_any_injury_or_death
        FROM long
        GROUP BY year, vehicle_group
        ORDER BY year, vehicle_group
    """
    data = con.execute(query).df()
    con.close()

    groups = ["Taxi-coded crash", "Passenger-car-proxy-coded crash"]
    all_rows = pd.MultiIndex.from_product([YEARS, groups], names=["year", "vehicle_group"]).to_frame(index=False)
    data = all_rows.merge(data, on=["year", "vehicle_group"], how="left")
    count_columns = ["crashes_with_complete_outcomes", "recorded_casualties", "crashes_with_any_injury_or_death"]
    data[count_columns] = data[count_columns].fillna(0).astype("int64")
    data["casualties_per_crash"] = data["recorded_casualties"] / data["crashes_with_complete_outcomes"].replace(0, pd.NA)
    data["share_crashes_with_injury_or_death"] = (
        data["crashes_with_any_injury_or_death"] / data["crashes_with_complete_outcomes"].replace(0, pd.NA)
    )
    data["share_crashes_with_injury_or_death_pct"] = data["share_crashes_with_injury_or_death"] * 100

    values1 = data[[
        "year", "vehicle_group", "crashes_with_complete_outcomes", "recorded_casualties", "casualties_per_crash"
    ]].copy()
    values1.to_csv(OUT / "values_1.csv", index=False, float_format="%.8f")
    values2 = data[[
        "year", "vehicle_group", "crashes_with_complete_outcomes", "crashes_with_any_injury_or_death",
        "share_crashes_with_injury_or_death", "share_crashes_with_injury_or_death_pct"
    ]].copy()
    values2.to_csv(OUT / "values_2.csv", index=False, float_format="%.8f")

    plt.style.use("seaborn-v0_8-whitegrid")
    colors = {groups[0]: "#c55a11", groups[1]: "#1f77b4"}

    fig, ax = plt.subplots(figsize=(10.8, 6.2))
    for group in groups:
        d = data[data.vehicle_group == group]
        ax.plot(d.year, d.casualties_per_crash, marker="o", linewidth=2.2, markersize=4.5,
                color=colors[group], label=group)
    ax.set_title("Recorded casualties per crash by vehicle-group proxy, NYC, 2013–2025", fontsize=14, pad=14)
    ax.set_ylabel("Recorded people injured plus killed per crash")
    ax.set_xlabel("Crash year")
    ax.set_xticks(YEARS)
    ax.tick_params(axis="x", rotation=45)
    ax.legend(frameon=False, loc="best")
    fig.text(0.5, 0.015,
             "Crash-level totals, not vehicle-specific or per-trip risk; car labels proxy private cars, and groups overlap.",
             ha="center", fontsize=9, color="#444444")
    fig.tight_layout(rect=(0, 0.05, 1, 1))
    fig.savefig(OUT / "option_1.png", dpi=180, bbox_inches="tight")
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(10.8, 6.2))
    for group in groups:
        d = data[data.vehicle_group == group]
        ax.plot(d.year, d.share_crashes_with_injury_or_death_pct, marker="o", linewidth=2.2, markersize=4.5,
                color=colors[group], label=group)
    ax.set_title("Crashes with injury or death by vehicle-group proxy, NYC, 2013–2025", fontsize=14, pad=14)
    ax.set_ylabel("Crashes with ≥1 person injured or killed (%)")
    ax.set_xlabel("Crash year")
    ax.set_xticks(YEARS)
    ax.tick_params(axis="x", rotation=45)
    ax.legend(frameon=False, loc="best")
    fig.text(0.5, 0.015,
             "Crash-level share, not vehicle-specific or per-trip risk; car labels proxy private cars, and groups overlap.",
             ha="center", fontsize=9, color="#444444")
    fig.tight_layout(rect=(0, 0.05, 1, 1))
    fig.savefig(OUT / "option_2.png", dpi=180, bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    main()
