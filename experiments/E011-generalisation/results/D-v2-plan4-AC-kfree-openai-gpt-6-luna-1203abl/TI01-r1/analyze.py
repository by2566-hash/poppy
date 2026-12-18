from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "out"
SOURCE = (ROOT / "data" / "crashes.parquet").as_posix().replace("'", "''")
VEHICLE_COLUMNS = [f"vehicle_type_code{i}" for i in range(1, 6)]


def main():
    con = duckdb.connect()
    con.execute(f"CREATE VIEW crashes AS SELECT * FROM read_parquet('{SOURCE}')")
    taxi_condition = " OR ".join(
        f"UPPER(TRIM(COALESCE({column}, ''))) = 'TAXI'" for column in VEHICLE_COLUMNS
    )
    passenger_condition = " OR ".join(
        f"UPPER(TRIM(COALESCE({column}, ''))) = 'PASSENGER VEHICLE'"
        for column in VEHICLE_COLUMNS
    )
    base_sql = f"""
        WITH classified AS (
            SELECT year(crash_date) AS year, collision_id,
                   'Taxi code' AS vehicle_class,
                   number_of_persons_injured AS injured,
                   number_of_persons_killed AS killed
            FROM crashes
            WHERE crash_date >= DATE '2013-01-01' AND crash_date < DATE '2017-01-01'
              AND ({taxi_condition})
            UNION ALL
            SELECT year(crash_date) AS year, collision_id,
                   'Passenger-vehicle code' AS vehicle_class,
                   number_of_persons_injured AS injured,
                   number_of_persons_killed AS killed
            FROM crashes
            WHERE crash_date >= DATE '2013-01-01' AND crash_date < DATE '2017-01-01'
              AND ({passenger_condition})
        )
        SELECT * FROM classified
        WHERE injured IS NOT NULL AND killed IS NOT NULL
    """
    raw = con.execute(base_sql).df()
    con.close()

    summaries = []
    for (year, vehicle_class), group in raw.groupby(["year", "vehicle_class"], sort=True):
        crash_count = group["collision_id"].nunique()
        injury_or_death_count = int(((group["injured"] > 0) | (group["killed"] > 0)).sum())
        injured_sum = int(group["injured"].sum())
        summaries.append({
            "year": int(year),
            "vehicle_class": vehicle_class,
            "crash_count": int(crash_count),
            "crashes_with_injury_or_death": injury_or_death_count,
            "injury_or_death_crash_share": injury_or_death_count / crash_count,
            "persons_injured_sum": injured_sum,
            "mean_persons_injured_per_crash": injured_sum / crash_count,
        })
    values = pd.DataFrame(summaries)
    values.to_csv(OUT / "values_1.csv", index=False)
    values.to_csv(OUT / "values_2.csv", index=False)

    colors = {"Taxi code": "#a23b72", "Passenger-vehicle code": "#256d85"}
    labels = {"Taxi code": "Taxi-coded crashes", "Passenger-vehicle code": "Passenger-vehicle-coded crashes"}

    fig, ax = plt.subplots(figsize=(9.2, 5.4))
    for vehicle_class in colors:
        subset = values[values.vehicle_class == vehicle_class].sort_values("year")
        ax.plot(subset.year, subset.injury_or_death_crash_share * 100, marker="o",
                linewidth=2.3, markersize=6, color=colors[vehicle_class], label=labels[vehicle_class])
    ax.set_title("Share of crashes with injury or death\nTaxi-coded and passenger-vehicle-coded NYC crashes, 2013–2016", loc="left", weight="bold")
    ax.set_xlabel("Crash year")
    ax.set_ylabel("Crashes with ≥1 person injured or killed (%)")
    ax.set_xticks([2013, 2014, 2015, 2016])
    ax.set_ylim(bottom=0)
    ax.grid(axis="y", alpha=0.25)
    ax.legend(frameon=False)
    fig.text(0.01, 0.015, "Crash records are not trips; passenger-vehicle code absent after 2016. Whole-crash outcomes; class groups may overlap.", fontsize=8.5)
    fig.tight_layout(rect=(0, 0.05, 1, 1))
    fig.savefig(OUT / "option_1.png", dpi=180, bbox_inches="tight")
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(9.2, 5.4))
    for vehicle_class in colors:
        subset = values[values.vehicle_class == vehicle_class].sort_values("year")
        ax.plot(subset.year, subset.mean_persons_injured_per_crash, marker="o",
                linewidth=2.3, markersize=6, color=colors[vehicle_class], label=labels[vehicle_class])
    ax.set_title("Mean persons injured per crash\nTaxi-coded and passenger-vehicle-coded NYC crashes, 2013–2016", loc="left", weight="bold")
    ax.set_xlabel("Crash year")
    ax.set_ylabel("Persons injured per crash")
    ax.set_xticks([2013, 2014, 2015, 2016])
    ax.set_ylim(bottom=0)
    ax.grid(axis="y", alpha=0.25)
    ax.legend(frameon=False)
    fig.text(0.01, 0.015, "Crash records are not trips; passenger-vehicle code absent after 2016. Injuries are whole-crash totals; class groups may overlap.", fontsize=8.5)
    fig.tight_layout(rect=(0, 0.05, 1, 1))
    fig.savefig(OUT / "option_2.png", dpi=180, bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    main()
