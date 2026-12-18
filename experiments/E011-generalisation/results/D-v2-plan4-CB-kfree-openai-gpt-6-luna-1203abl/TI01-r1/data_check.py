import csv
import re

import duckdb
import pandas as pd


DATA = "data/crashes.parquet"
TYPE_COLS = [f"vehicle_type_code{i}" for i in range(1, 6)]
OUTCOME_COLS = ["number_of_persons_injured", "number_of_persons_killed"]
YEARS = list(range(2013, 2026))


def normalize(value):
    if pd.isna(value):
        return ""
    return re.sub(r"\s+", " ", str(value).strip().upper())


MISSING_TOKENS = {
    "", "-", "?", "N/A", "NA", "N.A.", "N?A", "NONE", "NULL",
    "UNKNOWN", "UNK", "UNKN", "UNKNOW", "UNKWN", "UNKNWN", "UKN", "UKNOWN",
}


def is_missing_code(value):
    v = normalize(value)
    return v in MISSING_TOKENS or v.startswith(("UNK", "UNKNOWN", "UKN", "N/A"))


def is_taxi(value):
    v = normalize(value)
    return bool(re.search(r"\bTAXI\b", v) or v == "YELLOW CAB")


PRIVATE_CAR_CODES = {
    "CAR", "CAR/SUV", "PASS", "PASSENGER", "PASSENGER VEHICLE",
    "PASSENGER VEH", "PASSANGER", "SEDAN", "2 DR SEDAN", "2-DOOR SEDAN",
    "2 DOOR SEDAN", "4 DR SEDAN", "4-DOOR SEDAN", "4 DOOR SEDAN",
    "2DR SEDAN", "4DR SEDAN", "2DR", "4DR", "2 DOOR", "4 DOOR",
    "SUV", "SPORT UTILITY / STATION WAGON", "STATION WAGON/SPORT UTILITY VEHICLE",
    "STATION WAGON", "STATION WAGON/SUV", "SUBURBAN", "SUBN", "SUBN WHI",
    "WAGON", "SW", "SW/SUV", "4D", "4DS", "4DSD", "4SEDN", "2D", "2DS",
    "SUDAN", "SUDN", "P/V",
}


def is_private_car(value):
    v = normalize(value)
    return v in PRIVATE_CAR_CODES


def check_rows(rows, include_outcomes):
    facts = []

    def add(fact, value):
        facts.append((fact, str(value)))

    rows = rows.copy()
    rows["year"] = pd.to_datetime(rows["crash_date"]).dt.year
    rows = rows[rows["year"].between(2013, 2025)].copy()
    rows["taxi"] = rows[TYPE_COLS].apply(lambda row: any(is_taxi(v) for v in row), axis=1)
    rows["private_car"] = rows[TYPE_COLS].apply(lambda row: any(is_private_car(v) for v in row), axis=1)
    rows["target"] = rows["taxi"] | rows["private_car"]

    add("rows_in_year_range", len(rows))
    for year in YEARS:
        ry = rows[rows["year"] == year]
        add(f"year_{year}_rows_in_year_range", len(ry))
        add(f"year_{year}_taxi_group_rows_before_outcome_filter", int(ry["taxi"].sum()))
        add(f"year_{year}_private_car_group_rows_before_outcome_filter", int(ry["private_car"].sum()))
        add(f"year_{year}_both_groups_rows", int((ry["taxi"] & ry["private_car"]).sum()))
        add(f"year_{year}_target_union_rows", int(ry["target"].sum()))
        if len(ry):
            min_date = pd.to_datetime(ry["crash_date"]).min().date().isoformat()
            max_date = pd.to_datetime(ry["crash_date"]).max().date().isoformat()
            add(f"year_{year}_date_coverage", f"{min_date} to {max_date}")
            add(f"year_{year}_partial_coverage", min_date != f"{year}-01-01" or max_date != f"{year}-12-31")
        else:
            add(f"year_{year}_date_coverage", "no rows")
            add(f"year_{year}_partial_coverage", "no rows")

    for col in TYPE_COLS:
        normalized = rows[col].map(normalize)
        null_count = int(rows[col].isna().sum())
        missing_tokens = int(normalized.map(is_missing_code).sum() - null_count)
        other_default = int(normalized.isin({"OTHER", "OTH"}).sum())
        numeric_only = int(normalized.str.fullmatch(r"\d+").sum())
        add(f"{col}_null_rows_in_year_range_before_vehicle_filter", null_count)
        add(f"{col}_blank_or_unknown_token_rows_in_year_range_before_vehicle_filter", missing_tokens)
        add(f"{col}_other_default_rows_in_year_range_before_vehicle_filter", other_default)
        add(f"{col}_numeric_only_suspicious_rows_in_year_range_before_vehicle_filter", numeric_only)
        taxi_label_rows = int(normalized.map(lambda v: bool(re.search(r"\bTAXI\b", v) or v == "YELLOW CAB")).sum())
        passenger_label_rows = int(normalized.isin(PRIVATE_CAR_CODES).sum())
        add(f"{col}_explicit_taxi_code_cells", taxi_label_rows)
        add(f"{col}_explicit_passenger_car_code_cells", passenger_label_rows)

    population = rows[rows["target"]]
    if include_outcomes:
        for col in OUTCOME_COLS:
            add(f"{col}_missing_rows_in_target_union_population", int(population[col].isna().sum()))
        both_outcomes_present = population[OUTCOME_COLS].notna().all(axis=1)
    for year in YEARS:
        py = population[population["year"] == year]
        add(f"year_{year}_plan_population_rows", len(py))
        if include_outcomes:
            add(f"year_{year}_rows_with_both_outcomes_observed", int(both_outcomes_present.loc[py.index].sum()))
            add(f"year_{year}_rows_excluded_for_missing_outcome", int((~both_outcomes_present.loc[py.index]).sum()))
            valid = py.loc[both_outcomes_present.loc[py.index]]
            add(f"year_{year}_taxi_denominator_rows_with_both_outcomes_observed", int(valid["taxi"].sum()))
            add(f"year_{year}_passenger_car_denominator_rows_with_both_outcomes_observed", int(valid["private_car"].sum()))

    add("plan_population_rows_all_years", len(population))
    if include_outcomes:
        add("rows_with_both_outcomes_observed_all_years", int(both_outcomes_present.sum()))
        add("rows_excluded_for_missing_outcome_all_years", int((~both_outcomes_present).sum()))

    return facts


def main():
    for plan_id in (1, 2):
        selected = ["crash_date", *TYPE_COLS]
        if plan_id == 2:
            selected.extend(OUTCOME_COLS)
        query = f"SELECT {', '.join(selected)} FROM read_parquet(?) WHERE year(crash_date) BETWEEN 2013 AND 2025"
        df = duckdb.connect().execute(query, [DATA]).fetchdf()
        facts = check_rows(df, include_outcomes=(plan_id == 2))
        with open(f"out/check_{plan_id}.csv", "w", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(["fact", "value"])
            writer.writerows(facts)
    print("Wrote data checks for both plans.")


if __name__ == "__main__":
    main()
