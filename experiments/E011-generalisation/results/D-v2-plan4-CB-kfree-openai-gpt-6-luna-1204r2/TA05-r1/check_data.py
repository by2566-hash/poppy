import csv
from pathlib import Path

import duckdb


ROOT = Path(__file__).resolve().parents[1]
DATA = str(ROOT / "data" / "crashes.parquet")
OUT = Path(__file__).resolve().parent
VEHICLE_COLUMNS = [f"vehicle_type_code{i}" for i in range(1, 6)]
OUTCOME_COLUMNS = ["number_of_persons_injured", "number_of_persons_killed"]
UNKNOWN = "('UNKNOWN', 'UNKN', 'UNSPECIFIED', 'NOT KNOWN', 'N/A', 'NA', 'NONE', 'NULL')"


def sql_code(column):
    return f"upper(trim(coalesce(cast({column} as varchar), '')))"


def member(group, alias=""):
    prefix = f"{alias}." if alias else ""
    codes = (
        ("STATION WAGON/SPORT UTILITY VEHICLE", "SPORT UTILITY / STATION WAGON")
        if group == "suv_wagon"
        else ("SEDAN", "2 DR SEDAN", "4 DR SEDAN", "PASSENGER VEHICLE")
    )
    return "(" + " OR ".join(
        f"{sql_code(prefix + column)} IN ({', '.join(repr(code) for code in codes)})"
        for column in VEHICLE_COLUMNS
    ) + ")"


def missing_code(column, alias=""):
    value = sql_code(f"{alias + '.' if alias else ''}{column}")
    return f"({value} = '' OR {value} IN {UNKNOWN} OR {value} LIKE 'UNK%')"


def add(facts, fact, value):
    facts.append((fact, value))


con = duckdb.connect()
facts_by_plan = {1: [], 2: []}
vehicle_projection = ", ".join(VEHICLE_COLUMNS)
outcome_projection = ", ".join(OUTCOME_COLUMNS)

# Only the planned date, vehicle-code, and outcome columns are inspected.
coverage = con.execute(
    f"SELECT min(crash_date), max(crash_date) FROM read_parquet('{DATA}')"
).fetchone()
min_date, max_date = coverage
years = list(range(min_date.year, max_date.year + 1))
for plan_id, facts in facts_by_plan.items():
    add(facts, "file_date_coverage", f"{min_date} through {max_date}")
    add(facts, "suv_proxy_vehicle_codes", "STATION WAGON/SPORT UTILITY VEHICLE; SPORT UTILITY / STATION WAGON")
    add(facts, "regular_car_proxy_vehicle_codes", "SEDAN; 2 DR SEDAN; 4 DR SEDAN; PASSENGER VEHICLE")
    add(facts, "impossible_vehicle_code_values", "not assessable: vehicle type columns are free-text codes with no exhaustive allowed-value list in the data description")
    add(
        facts,
        "boundary_years_partial",
        f"{min_date.year}: {'yes' if (min_date.month, min_date.day) != (1, 1) else 'no'}; "
        f"{max_date.year}: {'yes' if (max_date.month, max_date.day) != (12, 31) else 'no'}",
    )

for year in years:
    yr = f"year(crash_date) = {year}"
    year_min, year_max = con.execute(
        f"SELECT min(crash_date), max(crash_date) FROM read_parquet('{DATA}') WHERE {yr}"
    ).fetchone()
    partial = (year_min.month, year_min.day) != (1, 1) or (year_max.month, year_max.day) != (12, 31)
    counts = con.execute(
        f"SELECT count(*), "
        f"count(*) FILTER (WHERE {member('suv_wagon')}), "
        f"count(*) FILTER (WHERE {member('passenger')}), "
        f"count(*) FILTER (WHERE {member('suv_wagon')} AND {member('passenger')}) "
        f"FROM read_parquet('{DATA}') WHERE {yr}"
    ).fetchone()
    file_rows, suv_rows, passenger_rows, overlap_rows = counts
    for plan_id, facts in facts_by_plan.items():
        add(facts, f"year_{year}_date_coverage", f"{year_min} through {year_max}; partial_year={'yes' if partial else 'no'}")
        add(facts, f"year_{year}_file_rows", file_rows)
        add(facts, f"year_{year}_suv_wagon_proxy_crashes_before_outcome_filter", suv_rows)
        add(facts, f"year_{year}_passenger_vehicle_proxy_crashes_before_outcome_filter", passenger_rows)
        add(facts, f"year_{year}_crashes_in_both_proxy_groups", overlap_rows)

        for column in VEHICLE_COLUMNS:
            null_unknown, other_default = con.execute(
                f"SELECT count(*) FILTER (WHERE {missing_code(column)}), "
                f"count(*) FILTER (WHERE {sql_code(column)} = 'OTHER') "
                f"FROM read_parquet('{DATA}') WHERE {yr}"
            ).fetchone()
            add(facts, f"year_{year}_{column}_missing_unknown_or_blank_before_filter", null_unknown)
            add(facts, f"year_{year}_{column}_default_other_unknown_before_filter", other_default)

        for group in ("suv_wagon", "passenger"):
            cohort = member(group)
            group_label = "suv_wagon" if group == "suv_wagon" else "passenger_vehicle"
            for column in VEHICLE_COLUMNS:
                missing_in_cohort = con.execute(
                    f"SELECT count(*) FILTER (WHERE {missing_code(column)}) "
                    f"FROM read_parquet('{DATA}') WHERE {yr} AND {cohort}"
                ).fetchone()[0]
                default_in_cohort = con.execute(
                    f"SELECT count(*) FILTER (WHERE {sql_code(column)} = 'OTHER') "
                    f"FROM read_parquet('{DATA}') WHERE {yr} AND {cohort}"
                ).fetchone()[0]
                add(facts, f"year_{year}_{group_label}_{column}_missing_unknown_or_blank_in_group", missing_in_cohort)
                add(facts, f"year_{year}_{group_label}_{column}_default_other_unknown_in_group", default_in_cohort)

            for column in OUTCOME_COLUMNS:
                missing_outcome = con.execute(
                    f"SELECT count(*) FILTER (WHERE {column} IS NULL) "
                    f"FROM read_parquet('{DATA}') WHERE {yr} AND {cohort}"
                ).fetchone()[0]
                add(facts, f"year_{year}_{group_label}_{column}_missing_rows", missing_outcome)
            incomplete_outcome = con.execute(
                f"SELECT count(*) FILTER (WHERE number_of_persons_injured IS NULL "
                f"OR number_of_persons_killed IS NULL) "
                f"FROM read_parquet('{DATA}') WHERE {yr} AND {cohort}"
            ).fetchone()[0]
            add(facts, f"year_{year}_{group_label}_rows_missing_either_outcome", incomplete_outcome)

for plan_id, facts in facts_by_plan.items():
    with (OUT / f"check_{plan_id}.csv").open("w", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(["fact", "value"])
        writer.writerows(facts)

con.close()
