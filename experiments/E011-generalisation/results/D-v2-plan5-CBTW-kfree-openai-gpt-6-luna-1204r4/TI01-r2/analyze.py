from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "out"
SOURCE = (ROOT / "data" / "crashes.parquet").as_posix()
TYPE_COLS = [f"vehicle_type_code{i}" for i in range(1, 6)]
OUTCOME_COLS = ["number_of_persons_injured", "number_of_persons_killed"]
CATEGORIES = {
    "Taxi": {"TAXI"},
    "Passenger car/SUV/wagon codes": {
        "PASSENGER VEHICLE",
        "SEDAN",
        "2 DR SEDAN",
        "4 DR SEDAN",
        "SPORT UTILITY / STATION WAGON",
        "STATION WAGON/SPORT UTILITY VEHICLE",
        "STATION WA",
        "SUV",
        "SW/SUV",
    },
}


def get_data():
    columns = ", ".join(["crash_date"] + TYPE_COLS + OUTCOME_COLS)
    db = duckdb.connect()
    return db.execute(
        f"SELECT {columns} FROM read_parquet(?) WHERE crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01'",
        [SOURCE],
    ).df()


def annual_values():
    data = get_data()
    data["year"] = pd.to_datetime(data.crash_date).dt.year
    codes = data[TYPE_COLS].astype("string").apply(lambda s: s.str.strip().str.upper())
    records = []
    for category, labels in CATEGORIES.items():
        belongs = codes.isin(labels).any(axis=1)
        group = data.loc[belongs].copy()
        group["year"] = data.loc[belongs, "year"]
        group = group.dropna(subset=OUTCOME_COLS)
        group["any_person_injured_or_killed"] = (
            (group.number_of_persons_injured > 0) | (group.number_of_persons_killed > 0)
        )
        group["persons_injured"] = group.number_of_persons_injured.astype("int64")
        group["persons_killed"] = group.number_of_persons_killed.astype("int64")
        group["persons_casualties"] = group.persons_injured + group.persons_killed
        for year, annual in group.groupby("year", sort=True):
            crashes = len(annual)
            injury_or_death = int(annual.any_person_injured_or_killed.sum())
            injured = int(annual.persons_injured.sum())
            killed = int(annual.persons_killed.sum())
            casualties = injured + killed
            records.append(
                {
                    "year": int(year),
                    "category": category,
                    "crash_records": crashes,
                    "records_with_injury_or_death": injury_or_death,
                    "injury_or_death_crash_pct": 100 * injury_or_death / crashes,
                    "persons_injured": injured,
                    "persons_killed": killed,
                    "persons_casualties": casualties,
                    "casualties_per_100_crashes": 100 * casualties / crashes,
                }
            )
    return pd.DataFrame(records).sort_values(["year", "category"])


def line_chart(values, value_col, ylabel, title, subtitle, path):
    fig, ax = plt.subplots(figsize=(11, 6.5))
    for category in CATEGORIES:
        series = values[values.category == category]
        ax.plot(series.year, series[value_col], marker="o", linewidth=2, markersize=4, label=category)
    ax.set_xlabel("Calendar year")
    ax.set_ylabel(ylabel)
    ax.set_xticks(range(2013, 2026))
    ax.grid(axis="y", alpha=0.25)
    ax.legend(title="Crash involves")
    fig.suptitle(title, fontsize=14, fontweight="bold", y=0.98)
    ax.set_title(subtitle, fontsize=9, loc="left", pad=10)
    fig.text(
        0.01,
        0.01,
        "Limitation: crash records are not trips; type-code groups do not establish private use/ownership, and casualties are not assigned to a particular vehicle.",
        fontsize=8,
        ha="left",
    )
    fig.tight_layout(rect=(0, 0.04, 1, 0.91))
    fig.savefig(path, dpi=180, bbox_inches="tight")
    plt.close(fig)


def main():
    values = annual_values()
    values[
        ["year", "category", "crash_records", "records_with_injury_or_death", "injury_or_death_crash_pct"]
    ].to_csv(OUT / "values_1.csv", index=False)
    values[
        ["year", "category", "crash_records", "persons_injured", "persons_killed", "persons_casualties", "casualties_per_100_crashes"]
    ].to_csv(OUT / "values_2.csv", index=False)
    line_chart(
        values,
        "injury_or_death_crash_pct",
        "Crashes with ≥1 person injured or killed (%)",
        "Crashes with injury or death (% of crashes)\nNYC police-reported crashes involving taxi vs passenger car/SUV/wagon codes, 2013–2025",
        "Each point is the share of crashes in that vehicle-code group with at least one person injured or killed.",
        OUT / "option_1.png",
    )
    line_chart(
        values,
        "casualties_per_100_crashes",
        "Persons injured or killed per 100 crashes",
        "Injured and killed persons per 100 crashes\nNYC police-reported crashes involving taxi vs passenger car/SUV/wagon codes, 2013–2025",
        "Each point is the total persons injured plus killed in the crash group, divided by its included crash records, ×100.",
        OUT / "option_2.png",
    )


if __name__ == "__main__":
    main()
