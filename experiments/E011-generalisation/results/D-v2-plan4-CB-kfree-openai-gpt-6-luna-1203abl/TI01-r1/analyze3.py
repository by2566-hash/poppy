import re

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


DATA = "data/crashes.parquet"
TYPE_COLS = [f"vehicle_type_code{i}" for i in range(1, 6)]
YEARS = list(range(2013, 2026))
GROUPS = ["Taxi-coded", "Passenger-car-coded"]
PASSENGER_CAR_CODES = {
    "CAR", "CAR/SUV", "PASS", "PASSENGER", "PASSENGER VEHICLE",
    "PASSENGER VEH", "PASSANGER", "SEDAN", "2 DR SEDAN", "2-DOOR SEDAN",
    "2 DOOR SEDAN", "4 DR SEDAN", "4-DOOR SEDAN", "4 DOOR SEDAN",
    "2DR SEDAN", "4DR SEDAN", "2DR", "4DR", "2 DOOR", "4 DOOR",
    "SUV", "SPORT UTILITY / STATION WAGON", "STATION WAGON/SPORT UTILITY VEHICLE",
    "STATION WAGON", "STATION WAGON/SUV", "SUBURBAN", "SUBN", "SUBN WHI",
    "WAGON", "SW", "SW/SUV", "4D", "4DS", "4DSD", "4SEDN", "2D", "2DS",
    "SUDAN", "SUDN", "P/V",
}


def normalize(value):
    if pd.isna(value):
        return ""
    return re.sub(r"\s+", " ", str(value).strip().upper())


def is_taxi(value):
    v = normalize(value)
    return bool(re.search(r"\bTAXI\b", v) or v == "YELLOW CAB")


def assign_groups(frame):
    frame = frame.copy()
    frame["year"] = pd.to_datetime(frame["crash_date"]).dt.year
    frame["taxi"] = frame[TYPE_COLS].apply(lambda row: any(is_taxi(v) for v in row), axis=1)
    frame["passenger_car"] = frame[TYPE_COLS].apply(
        lambda row: any(normalize(v) in PASSENGER_CAR_CODES for v in row), axis=1
    )
    return frame


def main():
    columns = ["crash_date", *TYPE_COLS, "number_of_persons_killed"]
    query = f"SELECT {', '.join(columns)} FROM read_parquet(?) WHERE year(crash_date) BETWEEN 2013 AND 2025"
    frame = assign_groups(duckdb.connect().execute(query, [DATA]).fetchdf())
    population = frame[frame["taxi"] | frame["passenger_car"]].copy()
    population = population[population["number_of_persons_killed"].notna()]
    population["fatal_crash"] = population["number_of_persons_killed"] > 0

    records = []
    for year in YEARS:
        yearly = population[population["year"] == year]
        for group, code_col in (("Taxi-coded", "taxi"), ("Passenger-car-coded", "passenger_car")):
            group_rows = yearly[yearly[code_col]]
            denominator = len(group_rows)
            fatal_crashes = int(group_rows["fatal_crash"].sum())
            records.append({
                "year": year,
                "group": group,
                "crash_rows_with_death_count_observed": denominator,
                "crashes_with_at_least_one_death": fatal_crashes,
                "fatal_crash_share_pct": (100 * fatal_crashes / denominator) if denominator else None,
            })
    values = pd.DataFrame(records)
    values.to_csv("out/values_3.csv", index=False, float_format="%.6f")

    fig, ax = plt.subplots(figsize=(11, 6.5))
    colors = {"Taxi-coded": "#138A8A", "Passenger-car-coded": "#D07728"}
    for group in GROUPS:
        series = values[values["group"] == group]
        ax.plot(series["year"], series["fatal_crash_share_pct"], marker="o", linewidth=2.5,
                markersize=5, label=group, color=colors[group])
    ax.set_title("Share of taxi- or passenger-car-coded crashes with ≥1 death\nNYC, 2013–2025")
    fig.text(0.5, 0.91,
             "Death may occur to anyone in the crash; this is not fatality risk per trip or vehicle-specific.",
             ha="center", fontsize=10, color="#555555")
    ax.set_xlabel("Crash year")
    ax.set_ylabel("Crashes with ≥1 death (%)")
    ax.set_xticks(YEARS)
    ax.tick_params(axis="x", rotation=45)
    ax.grid(axis="y", color="#dddddd", linewidth=0.8)
    ax.spines[["top", "right"]].set_visible(False)
    ax.legend(frameon=False, loc="best")
    fig.tight_layout(rect=(0, 0, 1, 0.89))
    fig.savefig("out/option_3.png", dpi=180, bbox_inches="tight")
    plt.close(fig)
    print(values[values["year"].isin([2013, 2025])].to_string(index=False))


if __name__ == "__main__":
    main()
