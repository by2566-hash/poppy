import csv
import re

import duckdb
import pandas as pd


DATA = "data/crashes.parquet"
TYPE_COLS = [f"vehicle_type_code{i}" for i in range(1, 6)]
YEARS = list(range(2013, 2026))
MISSING_TOKENS = {
    "", "-", "?", "N/A", "NA", "N.A.", "N?A", "NONE", "NULL",
    "UNKNOWN", "UNK", "UNKN", "UNKNOW", "UNKWN", "UNKNWN", "UKN", "UKNOWN",
}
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


def is_passenger_car(value):
    return normalize(value) in PASSENGER_CAR_CODES


def is_missing_code(value):
    v = normalize(value)
    return v in MISSING_TOKENS or v.startswith(("UNK", "UNKNOWN", "UKN", "N/A"))


def main():
    columns = ["crash_date", *TYPE_COLS, "number_of_persons_killed"]
    query = f"SELECT {', '.join(columns)} FROM read_parquet(?) WHERE year(crash_date) BETWEEN 2013 AND 2025"
    rows = duckdb.connect().execute(query, [DATA]).fetchdf()
    rows["year"] = pd.to_datetime(rows["crash_date"]).dt.year
    rows["taxi"] = rows[TYPE_COLS].apply(lambda r: any(is_taxi(v) for v in r), axis=1)
    rows["passenger_car"] = rows[TYPE_COLS].apply(lambda r: any(is_passenger_car(v) for v in r), axis=1)
    rows["target"] = rows["taxi"] | rows["passenger_car"]
    population = rows[rows["target"]].copy()

    facts = []

    def add(fact, value):
        facts.append((fact, str(value)))

    add("rows_in_year_range", len(rows))
    add("plan_population_rows_all_years_before_death_missing_filter", len(population))
    add("number_of_persons_killed_missing_rows_in_target_population", int(population["number_of_persons_killed"].isna().sum()))
    for col in TYPE_COLS:
        normalized = rows[col].map(normalize)
        add(f"{col}_null_rows_in_year_range_before_vehicle_filter", int(rows[col].isna().sum()))
        add(f"{col}_blank_or_unknown_token_rows_in_year_range_before_vehicle_filter",
            int(normalized.map(is_missing_code).sum() - rows[col].isna().sum()))
        add(f"{col}_other_default_rows_in_year_range_before_vehicle_filter",
            int(normalized.isin({"OTHER", "OTH"}).sum()))
        add(f"{col}_numeric_only_suspicious_rows_in_year_range_before_vehicle_filter",
            int(normalized.str.fullmatch(r"\d+").sum()))

    valid = population[population["number_of_persons_killed"].notna()]
    add("rows_excluded_for_missing_death_count_all_years", len(population) - len(valid))
    for year in YEARS:
        yearly = rows[rows["year"] == year]
        py = population[population["year"] == year]
        vy = valid[valid["year"] == year]
        add(f"year_{year}_rows_in_year_range", len(yearly))
        add(f"year_{year}_taxi_group_rows_before_outcome_filter", int(yearly["taxi"].sum()))
        add(f"year_{year}_passenger_car_group_rows_before_outcome_filter", int(yearly["passenger_car"].sum()))
        add(f"year_{year}_both_groups_rows", int((yearly["taxi"] & yearly["passenger_car"]).sum()))
        add(f"year_{year}_plan_population_rows_before_death_missing_filter", len(py))
        add(f"year_{year}_rows_excluded_for_missing_death_count", int(py["number_of_persons_killed"].isna().sum()))
        add(f"year_{year}_taxi_denominator_rows_with_death_count_observed", int(vy["taxi"].sum()))
        add(f"year_{year}_passenger_car_denominator_rows_with_death_count_observed", int(vy["passenger_car"].sum()))
        if len(yearly):
            min_date = pd.to_datetime(yearly["crash_date"]).min().date().isoformat()
            max_date = pd.to_datetime(yearly["crash_date"]).max().date().isoformat()
            add(f"year_{year}_date_coverage", f"{min_date} to {max_date}")
            add(f"year_{year}_partial_coverage", min_date != f"{year}-01-01" or max_date != f"{year}-12-31")
        else:
            add(f"year_{year}_date_coverage", "no rows")
            add(f"year_{year}_partial_coverage", "no rows")

    with open("out/check_3.csv", "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["fact", "value"])
        writer.writerows(facts)
    print(f"Wrote data check for {len(rows)} planned-year crash rows.")


if __name__ == "__main__":
    main()
