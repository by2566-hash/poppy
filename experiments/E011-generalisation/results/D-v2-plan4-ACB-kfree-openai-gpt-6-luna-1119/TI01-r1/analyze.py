import re

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


SOURCE = "data/crashes.parquet"
YEARS = range(2013, 2026)
VEHICLE_COLUMNS = [f"vehicle_type_code{i}" for i in range(1, 6)]
OUTCOMES = ["number_of_persons_injured", "number_of_persons_killed"]
TAXI_RE = re.compile(r"\bTAXI\b|\bYELLOW\s+CAB\b|^CAB$|\bPETIT\s+CAB\b")
PASSENGER_RE = re.compile(r"PASSENGER|SEDAN|STATION\s*WAGON|SPORT\s*UTILITY|\bSUV\b|\b[24]\s*DR\b")
GROUPS = ["Taxi-coded", "Passenger-car proxy"]


def load_population():
    columns = ["crash_date", *VEHICLE_COLUMNS, *OUTCOMES]
    frame = duckdb.sql(
        "SELECT " + ", ".join(columns) + f" FROM read_parquet('{SOURCE}')"
    ).df()
    frame["crash_date"] = pd.to_datetime(frame["crash_date"], errors="coerce")
    frame = frame[frame["crash_date"].dt.year.between(2013, 2025)].copy()
    frame["year"] = frame["crash_date"].dt.year

    taxi_match = pd.Series(False, index=frame.index)
    passenger_match = pd.Series(False, index=frame.index)
    for column in VEHICLE_COLUMNS:
        labels = frame[column].fillna("").astype(str).str.strip().str.upper().str.replace(r"\s+", " ", regex=True)
        taxi_match |= labels.str.contains(TAXI_RE)
        passenger_match |= labels.str.contains(PASSENGER_RE) & ~labels.str.contains(TAXI_RE)
    frame["complete_outcomes"] = frame[OUTCOMES].notna().all(axis=1) & frame[OUTCOMES].ge(0).all(axis=1)
    frame["any_injury_or_death"] = (
        frame["number_of_persons_injured"].gt(0) | frame["number_of_persons_killed"].gt(0)
    )
    frame["total_people_injured_or_killed"] = frame[OUTCOMES].sum(axis=1)
    frame["taxi_match"] = taxi_match
    frame["passenger_car_proxy_match"] = passenger_match
    frame = frame[
        frame["complete_outcomes"] & (frame["taxi_match"] | frame["passenger_car_proxy_match"])
    ].copy()

    pieces = []
    for group, field in ((GROUPS[0], "taxi_match"), (GROUPS[1], "passenger_car_proxy_match")):
        selected = frame[frame[field]].copy()
        selected["group"] = group
        pieces.append(selected)
    return pd.concat(pieces, ignore_index=True)


def write_option_1(data):
    values = (
        data.groupby(["year", "group"], as_index=False)
        .agg(
            eligible_crash_records=("any_injury_or_death", "size"),
            crashes_with_injury_or_death=("any_injury_or_death", "sum"),
        )
    )
    values["crashes_with_injury_or_death"] = values["crashes_with_injury_or_death"].astype(int)
    values["percent_crashes_with_injury_or_death"] = (
        100 * values["crashes_with_injury_or_death"] / values["eligible_crash_records"]
    )
    values.to_csv("out/values_1.csv", index=False)

    fig, ax = plt.subplots(figsize=(10.5, 6))
    for group in GROUPS:
        subset = values[values["group"] == group]
        ax.plot(subset["year"], subset["percent_crashes_with_injury_or_death"], marker="o", linewidth=2, label=group)
    ax.set_title("Crashes with a reported injury or death\nTaxi-coded vs passenger-car-proxy crashes, NYC, 2013–2025", pad=16)
    ax.set_xlabel("Crash year")
    ax.set_ylabel("Crashes with injury/death (%)")
    ax.set_xticks(list(YEARS))
    ax.tick_params(axis="x", rotation=45)
    ax.grid(axis="y", alpha=0.25)
    ax.legend(frameon=False)
    fig.text(
        0.01,
        0.01,
        "Share among crash records with complete person-count fields; categories may overlap. Not a per-trip risk: trip exposure and private ownership are unavailable, and people harmed are not tied to a vehicle.",
        ha="left",
        va="bottom",
        fontsize=8,
        wrap=True,
    )
    fig.tight_layout(rect=[0, 0.065, 1, 1])
    fig.savefig("out/option_1.png", dpi=180, bbox_inches="tight")
    plt.close(fig)


def write_option_2(data):
    values = (
        data.groupby(["year", "group"], as_index=False)
        .agg(
            eligible_crash_records=("total_people_injured_or_killed", "size"),
            reported_persons_injured=("number_of_persons_injured", "sum"),
            reported_persons_killed=("number_of_persons_killed", "sum"),
        )
    )
    values["reported_persons_injured"] = values["reported_persons_injured"].astype(int)
    values["reported_persons_killed"] = values["reported_persons_killed"].astype(int)
    values["reported_people_injured_or_killed"] = values["reported_persons_injured"] + values["reported_persons_killed"]
    values["people_injured_or_killed_per_crash"] = (
        values["reported_people_injured_or_killed"] / values["eligible_crash_records"]
    )
    values.to_csv("out/values_2.csv", index=False)

    fig, ax = plt.subplots(figsize=(10.5, 6))
    for group in GROUPS:
        subset = values[values["group"] == group]
        ax.plot(subset["year"], subset["people_injured_or_killed_per_crash"], marker="o", linewidth=2, label=group)
    ax.set_title("Reported people injured or killed per crash\nTaxi-coded vs passenger-car-proxy crashes, NYC, 2013–2025", pad=16)
    ax.set_xlabel("Crash year")
    ax.set_ylabel("Reported people injured or killed per crash")
    ax.set_xticks(list(YEARS))
    ax.tick_params(axis="x", rotation=45)
    ax.grid(axis="y", alpha=0.25)
    ax.legend(frameon=False)
    fig.text(
        0.01,
        0.01,
        "Mean reported casualties per crash record with complete person-count fields; categories may overlap. Not a per-trip risk: trip exposure and private ownership are unavailable, and people harmed are not tied to a vehicle.",
        ha="left",
        va="bottom",
        fontsize=8,
        wrap=True,
    )
    fig.tight_layout(rect=[0, 0.065, 1, 1])
    fig.savefig("out/option_2.png", dpi=180, bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    population = load_population()
    write_option_1(population)
    write_option_2(population)
