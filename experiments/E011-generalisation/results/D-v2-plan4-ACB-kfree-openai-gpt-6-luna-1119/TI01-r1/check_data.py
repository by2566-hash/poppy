import csv
import re
from collections import Counter

import duckdb


SOURCE = "data/crashes.parquet"
YEARS = range(2013, 2026)
VEHICLE_COLUMNS = [f"vehicle_type_code{i}" for i in range(1, 6)]
OUTCOME_COLUMNS = ["number_of_persons_injured", "number_of_persons_killed"]
CHECK_COLUMNS = ["crash_date", *VEHICLE_COLUMNS, *OUTCOME_COLUMNS]
UNKNOWN = {"", "UNKNOWN", "UNKN", "UNSPECIFIED", "NOT SPECIFIED", "N/A", "NA", "NONE", "NULL", "0", "?"}
DEFAULT = UNKNOWN | {"OTHER", "OTHER VEHICLE", "MISC", "NOT REPORTED"}
TAXI_RE = re.compile(r"\bTAXI\b|\bYELLOW\s+CAB\b|^CAB$|\bPETIT\s+CAB\b")
PASSENGER_RE = re.compile(
    r"PASSENGER|SEDAN|STATION\s*WAGON|SPORT\s*UTILITY|\bSUV\b|\b[24]\s*DR\b"
)


def norm(value):
    if value is None:
        return ""
    return " ".join(str(value).strip().upper().split())


def missing(value):
    value = norm(value)
    return value in UNKNOWN or value.startswith("UNK")


def groups(row):
    codes = [norm(row[c]) for c in VEHICLE_COLUMNS]
    taxi = any(TAXI_RE.search(code) for code in codes if not missing(code))
    passenger = any(
        PASSENGER_RE.search(code) and not TAXI_RE.search(code)
        for code in codes
        if not missing(code)
    )
    return taxi, passenger


def main():
    frame = duckdb.sql(
        "SELECT " + ", ".join(CHECK_COLUMNS) + f" FROM read_parquet('{SOURCE}')"
    ).df()
    frame["crash_date"] = __import__("pandas").to_datetime(frame["crash_date"], errors="coerce")
    source_missing_dates = int(frame["crash_date"].isna().sum())
    frame = frame[frame["crash_date"].dt.year.between(2013, 2025)].copy()
    frame["year"] = frame["crash_date"].dt.year
    membership = frame.apply(groups, axis=1, result_type="expand")
    frame["taxi_group"] = membership[0].astype(bool)
    frame["passenger_car_proxy_group"] = membership[1].astype(bool)
    population = frame[frame["taxi_group"] | frame["passenger_car_proxy_group"]].copy()

    facts = []

    def add(fact, value):
        facts.append((fact, value))

    add("rows_in_year_range_before_vehicle_group_filter", len(frame))
    add("crash_date_missing_or_invalid_in_source", source_missing_dates)
    add("rows_in_union_population", len(population))
    complete = population[OUTCOME_COLUMNS].notna().all(axis=1) & population[OUTCOME_COLUMNS].ge(0).all(axis=1)
    population["complete_outcomes"] = complete
    add("union_population_rows_with_any_missing_or_impossible_outcome", int((~complete).sum()))
    for year in YEARS:
        add(f"rows_in_year_range_before_vehicle_group_filter_{year}", int((frame["year"] == year).sum()))
        add(f"union_population_rows_{year}", int((population["year"] == year).sum()))
        add(f"taxi_group_rows_{year}", int(population.loc[population["year"] == year, "taxi_group"].sum()))
        add(
            f"passenger_car_proxy_group_rows_{year}",
            int(population.loc[population["year"] == year, "passenger_car_proxy_group"].sum()),
        )
        add(
            f"taxi_and_passenger_car_proxy_overlap_rows_{year}",
            int((population["year"].eq(year) & population["taxi_group"] & population["passenger_car_proxy_group"]).sum()),
        )
        for group_name, group_column in (("taxi", "taxi_group"), ("passenger_car_proxy", "passenger_car_proxy_group")):
            eligible = population["year"].eq(year) & population[group_column] & population["complete_outcomes"]
            add(f"{group_name}_complete_outcome_rows_{year}", int(eligible.sum()))
    add(
        "taxi_and_passenger_car_proxy_overlap_rows",
        int((population["taxi_group"] & population["passenger_car_proxy_group"]).sum()),
    )

    for column in VEHICLE_COLUMNS:
        for scope_name, scope in (("all_year_rows_before_group_filter", frame), ("union_population", population)):
            values = scope[column].map(norm)
            add(f"{column}_missing_or_unknown_{scope_name}", int(values.map(missing).sum()))
            add(f"{column}_default_or_other_{scope_name}", int(values.isin(DEFAULT).sum()))
        values = frame[column].map(norm)
        common = Counter(value for value in values if value and (TAXI_RE.search(value) or PASSENGER_RE.search(value)))
        add(f"{column}_recognized_group_labels", "; ".join(f"{value} ({count})" for value, count in common.most_common()))

    for column in OUTCOME_COLUMNS:
        add(f"{column}_missing_or_impossible_union_population", int((population[column].isna() | population[column].lt(0)).sum()))

    for year in YEARS:
        dated = frame.loc[frame["year"] == year, "crash_date"]
        if dated.empty:
            add(f"date_coverage_{year}", "no rows")
            add(f"year_is_partial_{year}", "yes: no rows")
        else:
            earliest = dated.min().date().isoformat()
            latest = dated.max().date().isoformat()
            partial = earliest != f"{year}-01-01" or latest != f"{year}-12-31"
            add(f"date_coverage_{year}", f"{earliest} through {latest}")
            add(f"year_is_partial_{year}", "yes" if partial else "no")

    with open("out/check_1.csv", "w", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(["fact", "value"])
        writer.writerows(facts)
    with open("out/check_2.csv", "w", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(["fact", "value"])
        writer.writerows(facts)


if __name__ == "__main__":
    main()
