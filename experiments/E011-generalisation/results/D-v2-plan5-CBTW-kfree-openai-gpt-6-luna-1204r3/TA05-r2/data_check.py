import csv
import re
from pathlib import Path

import duckdb
import pandas as pd


ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "out"
PARQUET = ROOT / "data" / "crashes.parquet"
VEHICLE_COLS = [f"vehicle_type_code{i}" for i in range(1, 6)]
UNKNOWN = {"", "UNKNOWN", "UNK", "UNSPECIFIED", "NOT SPECIFIED", "NOT REPORTED", "UNKNOWN VEHICLE", "UNKNOWN TYPE", "N/A", "NA", "NULL", "NONE", "NAN", "0"}
SUV_RE = re.compile(r"SUV|SPORT\s+UTILITY|STATION\s+WAGON/SPORT\s+UTILITY\s+VEHICLE", re.I)
CAR_RE = re.compile(r"PASSENGER\s+VEHICLE|SEDAN|COUPE|HATCHBACK", re.I)
PLAN_YEARS = list(range(2013, 2026))


def missing_vehicle(value):
    if pd.isna(value):
        return True
    value = str(value).strip().upper()
    return value in UNKNOWN or bool(re.fullmatch(r"\d+", value))


def get_year(value):
    return int(value.year)


def main():
    con = duckdb.connect()
    con.execute("SET threads=4")
    # Select only planned fields and final-plan years. File-wide endpoints use crash_date only.
    selected = ["crash_date", "number_of_persons_injured", "number_of_persons_killed", *VEHICLE_COLS]
    query = f"SELECT {', '.join(selected)} FROM read_parquet(?) WHERE crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01'"
    df = con.execute(query, [str(PARQUET)]).fetchdf()
    file_first, file_last = con.execute(
        "SELECT min(crash_date), max(crash_date) FROM read_parquet(?) WHERE crash_date IS NOT NULL",
        [str(PARQUET)],
    ).fetchone()
    df["year"] = df["crash_date"].map(get_year)
    df["date_text"] = df["crash_date"].astype(str)

    first_date = df["crash_date"].min()
    last_date = df["crash_date"].max()
    years = PLAN_YEARS
    all_years = df["year"].isin(years)
    vehicle_missing = {}
    values = {}
    for col in VEHICLE_COLS:
        vehicle_missing[col] = df[col].map(missing_vehicle)
        normalized = df[col].map(lambda x: "" if pd.isna(x) else str(x).strip().upper())
        values[col] = normalized

    suv_slots = []
    car_slots = []
    for col in VEHICLE_COLS:
        suv_slots.append(values[col].str.contains(SUV_RE, na=False) & ~vehicle_missing[col])
        car_slots.append(values[col].str.contains(CAR_RE, na=False) & ~vehicle_missing[col])
    suv_present = pd.concat(suv_slots, axis=1).any(axis=1)
    car_present = pd.concat(car_slots, axis=1).any(axis=1)
    group = pd.Series("excluded: neither", index=df.index, dtype="object")
    group.loc[suv_present & ~car_present] = "SUV only"
    group.loc[car_present & ~suv_present] = "regular car only"
    group.loc[suv_present & car_present] = "both SUV and regular car"
    df["group"] = group

    for plan_id, outcome_col in [(1, "number_of_persons_injured"), (2, "number_of_persons_killed")]:
        facts = []

        def fact(name, value):
            facts.append({"fact": name, "value": str(value)})

        fact("file_first_crash_date", file_first)
        fact("file_last_crash_date", file_last)
        fact("years_in_plan_scope", ", ".join(str(y) for y in years))
        fact("partial_year_at_start", f"{file_first.year}: {'yes' if file_first.month != 1 or file_first.day != 1 else 'no'}; first observed date {file_first}")
        fact("partial_year_at_end", f"{file_last.year}: {'yes' if file_last.month != 12 or file_last.day != 31 else 'no'}; last observed date {file_last}")
        fact("rows_in_date_year_scope", len(df))

        for y in years:
            ymask = df["year"] == y
            dates = df.loc[ymask, "crash_date"]
            expected_start, expected_end = f"{y}-01-01", f"{y}-12-31"
            partial = dates.min().strftime("%Y-%m-%d") > expected_start or dates.max().strftime("%Y-%m-%d") < expected_end
            fact(f"year_{y}_rows_in_scope", int(ymask.sum()))
            fact(f"year_{y}_observed_dates", f"{dates.min()} through {dates.max()}; partial by observed date range: {'yes' if partial else 'no'}")

        for col in VEHICLE_COLS:
            missing = vehicle_missing[col] & all_years
            fact(f"{col}_missing_or_unknown_rows_before_vehicle_filter", int(missing.sum()))
            fact(f"{col}_missing_or_unknown_share_before_vehicle_filter", f"{missing.sum() / len(df):.6%}")
            unknown_values = values[col].isin(UNKNOWN) & all_years
            fact(f"{col}_explicit_unknown_or_default_tokens", int(unknown_values.sum()))
            numeric_only = values[col].str.fullmatch(r"\d+", na=False)
            fact(f"{col}_numeric_only_impossible_code_rows", int(numeric_only.sum()))
            # Show the most frequent observed labels and counts to audit the planned patterns.
            counts = values[col].loc[~missing].value_counts().head(15)
            fact(f"{col}_top_15_nonmissing_values", " | ".join(f"{label}: {int(count)}" for label, count in counts.items()))
            selected_suv = values[col].str.contains(SUV_RE, na=False) & ~vehicle_missing[col]
            selected_car = values[col].str.contains(CAR_RE, na=False) & ~vehicle_missing[col]
            fact(f"{col}_SUV_pattern_rows", int(selected_suv.sum()))
            fact(f"{col}_regular_car_pattern_rows", int(selected_car.sum()))

        fact("exclusive_SUV_crash_rows_before_outcome_missing_filter", int((group == "SUV only").sum()))
        fact("exclusive_regular_car_crash_rows_before_outcome_missing_filter", int((group == "regular car only").sum()))
        fact("mixed_SUV_and_regular_car_crash_rows_excluded", int((group == "both SUV and regular car").sum()))
        fact("crashes_with_neither_target_category_excluded", int((group == "excluded: neither").sum()))
        for y in years:
            ymask = df["year"] == y
            fact(f"year_{y}_exclusive_SUV_crash_rows", int(((group == "SUV only") & ymask).sum()))
            fact(f"year_{y}_exclusive_regular_car_crash_rows", int(((group == "regular car only") & ymask).sum()))

        # The only outcome-related check permitted here is missingness, on the target population.
        target = group.isin(["SUV only", "regular car only"])
        missing_outcome = df[outcome_col].isna()
        fact(f"{outcome_col}_missing_rows_in_target_groups", int((target & missing_outcome).sum()))
        fact(f"{outcome_col}_missing_rows_in_exclusive_SUV_group", int((group.eq("SUV only") & missing_outcome).sum()))
        fact(f"{outcome_col}_missing_rows_in_exclusive_regular_car_group", int((group.eq("regular car only") & missing_outcome).sum()))
        fact(f"{outcome_col}_missing_rows_in_target_groups_by_year", " | ".join(f"{y}: {int((target & missing_outcome & (df['year'] == y)).sum())}" for y in years))

        with (OUT / f"check_{plan_id}.csv").open("w", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=["fact", "value"])
            writer.writeheader()
            writer.writerows(facts)


if __name__ == "__main__":
    main()
