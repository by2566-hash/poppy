from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "out"
PARQUET = str(ROOT / "data" / "crashes.parquet")
YEARS = range(2017, 2026)
CAR_CODES = [
    "PASSENGER VEHICLE",
    "SEDAN",
    "STATION WAGON/SPORT UTILITY VEHICLE",
    "SPORT UTILITY / STATION WAGON",
    "4 DR SEDAN",
    "2 DR SEDAN",
    "CONVERTIBLE",
    "3-DOOR",
]


def value_list(values):
    return ", ".join("'" + value.replace("'", "''") + "'" for value in values)


def group_flag(values):
    checks = [
        f"upper(trim(cast(vehicle_type_code{i} AS VARCHAR))) IN ({value_list(values)})"
        for i in range(1, 6)
    ]
    return "(" + " OR ".join(checks) + ")"


def main():
    taxi_flag = group_flag(["TAXI"])
    car_flag = group_flag(CAR_CODES)
    con = duckdb.connect()
    con.execute("SET threads=4")
    query = f"""
        WITH candidates AS (
            SELECT
                year(crash_date) AS year,
                number_of_persons_injured AS injured,
                number_of_persons_killed AS killed,
                {taxi_flag} AS taxi_flag,
                {car_flag} AS car_flag
            FROM read_parquet(?)
            WHERE year(crash_date) BETWEEN 2017 AND 2025
              AND number_of_persons_injured IS NOT NULL
              AND number_of_persons_killed IS NOT NULL
        ), grouped AS (
            SELECT year, 'Taxi-coded' AS group_name, injured, killed
            FROM candidates WHERE taxi_flag
            UNION ALL
            SELECT year, 'Passenger-car-coded' AS group_name, injured, killed
            FROM candidates WHERE car_flag
        )
        SELECT
            year,
            group_name,
            count(*) AS crash_rows_with_complete_outcomes,
            count(*) FILTER (WHERE injured > 0 OR killed > 0) AS crashes_with_any_injury_or_death,
            sum(injured) AS persons_injured,
            sum(killed) AS persons_killed
        FROM grouped
        GROUP BY year, group_name
        ORDER BY year, group_name
    """
    df = con.execute(query, [PARQUET]).df()
    con.close()
    full_index = pd.MultiIndex.from_product(
        [list(YEARS), ["Taxi-coded", "Passenger-car-coded"]],
        names=["year", "group_name"],
    )
    df = df.set_index(["year", "group_name"]).reindex(full_index).reset_index()
    count_cols = [
        "crash_rows_with_complete_outcomes",
        "crashes_with_any_injury_or_death",
        "persons_injured",
        "persons_killed",
    ]
    df[count_cols] = df[count_cols].fillna(0).astype("int64")
    df["share_crashes_with_any_injury_or_death"] = (
        df["crashes_with_any_injury_or_death"] / df["crash_rows_with_complete_outcomes"]
    )
    df["persons_injured_or_killed"] = df["persons_injured"] + df["persons_killed"]
    df["mean_persons_injured_or_killed_per_crash"] = (
        df["persons_injured_or_killed"] / df["crash_rows_with_complete_outcomes"]
    )

    cols = [
        "year",
        "group_name",
        "crash_rows_with_complete_outcomes",
        "crashes_with_any_injury_or_death",
        "share_crashes_with_any_injury_or_death",
        "persons_injured",
        "persons_killed",
        "persons_injured_or_killed",
        "mean_persons_injured_or_killed_per_crash",
    ]
    for option_id in (1, 2):
        df[cols].to_csv(OUT / f"values_{option_id}.csv", index=False)

    colors = {"Taxi-coded": "#d95f02", "Passenger-car-coded": "#1b6ca8"}
    labels = {"Taxi-coded": "Taxi-coded crashes", "Passenger-car-coded": "Passenger-car-coded crashes"}
    footnote = (
        "NYC police-reported crashes; taxi = exact TAXI code, passenger-car proxy = selected sedan/passenger-car labels in any vehicle slot. "
        "Not safety per trip; outcomes cover everyone in the crash. 2013–2016 omitted because labels changed."
    )

    fig, ax = plt.subplots(figsize=(10, 6))
    for group in labels:
        part = df[df.group_name == group]
        ax.plot(
            part.year,
            part.share_crashes_with_any_injury_or_death * 100,
            marker="o",
            linewidth=2.4,
            markersize=5,
            color=colors[group],
            label=labels[group],
        )
    ax.set_title(
        "Share of NYC Police-Reported Taxi- and Passenger-Car-Coded Crashes\nwith Injury or Death (2017–2025; all people in crash)",
        fontsize=14,
        pad=15,
    )
    ax.set_xlabel("Calendar year")
    ax.set_ylabel("Crashes with ≥1 person injured or killed (%)")
    ax.set_xticks(list(YEARS))
    ax.set_ylim(bottom=0)
    ax.grid(axis="y", alpha=0.25)
    ax.legend(frameon=False)
    fig.text(0.5, 0.02, footnote, ha="center", fontsize=8.5, wrap=True)
    fig.tight_layout(rect=(0, 0.06, 1, 1))
    fig.savefig(OUT / "option_1.png", dpi=180, bbox_inches="tight")
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(10, 6))
    for group in labels:
        part = df[df.group_name == group]
        ax.plot(
            part.year,
            part.mean_persons_injured_or_killed_per_crash,
            marker="o",
            linewidth=2.4,
            markersize=5,
            color=colors[group],
            label=labels[group],
        )
    ax.set_title(
        "NYC Police-Reported Taxi- and Passenger-Car-Coded Crashes:\nMean People Injured or Killed per Crash (2017–2025)",
        fontsize=14,
        pad=15,
    )
    ax.set_xlabel("Calendar year")
    ax.set_ylabel("Mean people injured or killed per crash")
    ax.set_xticks(list(YEARS))
    ax.set_ylim(bottom=0)
    ax.grid(axis="y", alpha=0.25)
    ax.legend(frameon=False)
    fig.text(0.5, 0.02, footnote, ha="center", fontsize=8.5, wrap=True)
    fig.tight_layout(rect=(0, 0.06, 1, 1))
    fig.savefig(OUT / "option_2.png", dpi=180, bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    main()
