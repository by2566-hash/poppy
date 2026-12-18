import re

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


DATA = "data/crashes.parquet"
TYPE_COLS = [f"vehicle_type_code{i}" for i in range(1, 6)]
OUTCOME_COLS = ["number_of_persons_injured", "number_of_persons_killed"]
YEARS = list(range(2013, 2026))
GROUPS = ["Taxi-coded", "Passenger-car-coded"]


def normalize(value):
    if pd.isna(value):
        return ""
    return re.sub(r"\s+", " ", str(value).strip().upper())


def is_taxi(value):
    v = normalize(value)
    return bool(re.search(r"\bTAXI\b", v) or v == "YELLOW CAB")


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


def is_passenger_car(value):
    return normalize(value) in PASSENGER_CAR_CODES


def assign_groups(frame):
    frame = frame.copy()
    frame["year"] = pd.to_datetime(frame["crash_date"]).dt.year
    frame["taxi"] = frame[TYPE_COLS].apply(lambda row: any(is_taxi(v) for v in row), axis=1)
    frame["passenger_car"] = frame[TYPE_COLS].apply(
        lambda row: any(is_passenger_car(v) for v in row), axis=1
    )
    return frame


def write_option_1(frame):
    target = frame[frame["taxi"] | frame["passenger_car"]]
    records = []
    for year in YEARS:
        yearly = target[target["year"] == year]
        records.extend([
            {"year": year, "group": "Taxi-coded", "crash_rows": int(yearly["taxi"].sum())},
            {"year": year, "group": "Passenger-car-coded", "crash_rows": int(yearly["passenger_car"].sum())},
        ])
    values = pd.DataFrame(records)
    values.to_csv("out/values_1.csv", index=False)

    fig, ax = plt.subplots(figsize=(11, 6.5))
    colors = {"Taxi-coded": "#138A8A", "Passenger-car-coded": "#D07728"}
    for group in GROUPS:
        series = values[values["group"] == group]
        ax.plot(series["year"], series["crash_rows"], marker="o", linewidth=2.5,
                markersize=5, label=group, color=colors[group])
    ax.set_title("Annual NYC crash rows involving taxi- or passenger-car-coded vehicles\n2013–2025")
    fig.text(0.5, 0.91,
             "Raw crash counts, not per-trip safety; code groups can overlap and do not identify private ownership.",
             ha="center", fontsize=10, color="#555555")
    ax.set_xlabel("Crash year")
    ax.set_ylabel("Distinct police-reported crash rows")
    ax.set_xticks(YEARS)
    ax.tick_params(axis="x", rotation=45)
    ax.grid(axis="y", color="#dddddd", linewidth=0.8)
    ax.spines[["top", "right"]].set_visible(False)
    ax.legend(frameon=False, loc="upper right")
    fig.tight_layout(rect=(0, 0, 1, 0.89))
    fig.savefig("out/option_1.png", dpi=180, bbox_inches="tight")
    plt.close(fig)
    return values


def write_option_2(frame):
    target = frame[frame["taxi"] | frame["passenger_car"]].copy()
    target = target[target[OUTCOME_COLS].notna().all(axis=1)].copy()
    target["casualty_crash"] = (
        (target["number_of_persons_injured"] > 0)
        | (target["number_of_persons_killed"] > 0)
    )

    records = []
    for year in YEARS:
        yearly = target[target["year"] == year]
        for group, mask_col in (("Taxi-coded", "taxi"), ("Passenger-car-coded", "passenger_car")):
            group_rows = yearly[yearly[mask_col]]
            denominator = len(group_rows)
            numerator = int(group_rows["casualty_crash"].sum())
            records.append({
                "year": year,
                "group": group,
                "crash_rows_with_both_outcomes_observed": denominator,
                "crashes_with_injury_or_death": numerator,
                "share_pct": (100 * numerator / denominator) if denominator else None,
            })
    values = pd.DataFrame(records)
    values.to_csv("out/values_2.csv", index=False, float_format="%.6f")

    fig, ax = plt.subplots(figsize=(11, 6.5))
    colors = {"Taxi-coded": "#138A8A", "Passenger-car-coded": "#D07728"}
    for group in GROUPS:
        series = values[values["group"] == group]
        ax.plot(series["year"], series["share_pct"], marker="o", linewidth=2.5,
                markersize=5, label=group, color=colors[group])
    ax.set_title("Share of taxi- or passenger-car-coded crash rows with any casualty\nNYC, 2013–2025")
    fig.text(0.5, 0.91,
             "Any injury or death anywhere in the crash; not risk per trip or vehicle-specific injury.",
             ha="center", fontsize=10, color="#555555")
    ax.set_xlabel("Crash year")
    ax.set_ylabel("Crashes with ≥1 injured or killed person (%)")
    ax.set_xticks(YEARS)
    ax.tick_params(axis="x", rotation=45)
    ax.grid(axis="y", color="#dddddd", linewidth=0.8)
    ax.spines[["top", "right"]].set_visible(False)
    ax.legend(frameon=False, loc="best")
    fig.tight_layout(rect=(0, 0, 1, 0.89))
    fig.savefig("out/option_2.png", dpi=180, bbox_inches="tight")
    plt.close(fig)
    return values


def main():
    con = duckdb.connect()
    option_1_columns = ["crash_date", *TYPE_COLS]
    query_1 = f"SELECT {', '.join(option_1_columns)} FROM read_parquet(?) WHERE year(crash_date) BETWEEN 2013 AND 2025"
    frame_1 = assign_groups(con.execute(query_1, [DATA]).fetchdf())
    first = write_option_1(frame_1)

    option_2_columns = ["crash_date", *TYPE_COLS, *OUTCOME_COLS]
    query_2 = f"SELECT {', '.join(option_2_columns)} FROM read_parquet(?) WHERE year(crash_date) BETWEEN 2013 AND 2025"
    frame_2 = assign_groups(con.execute(query_2, [DATA]).fetchdf())
    second = write_option_2(frame_2)
    print("Option 1 last year:")
    print(first[first["year"] == 2025].to_string(index=False))
    print("Option 2 first/last year:")
    print(second[second["year"].isin([2013, 2025])].to_string(index=False))


if __name__ == "__main__":
    main()
