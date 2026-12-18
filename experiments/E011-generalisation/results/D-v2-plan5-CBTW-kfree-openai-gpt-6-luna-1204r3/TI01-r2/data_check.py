import csv
import json
from pathlib import Path

import duckdb


ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "out"
PARQUET = ROOT / "data" / "crashes.parquet"
YEARS = range(2013, 2026)
VEHICLE_COLUMNS = [f"vehicle_type_code{i}" for i in range(1, 6)]
CAR_PATTERN = "PASSENGER VEHICLE|SEDAN|STATION WAGON|SPORT UTILITY|SUV"
def fact(rows, name, value):
    rows.append({"fact": name, "value": value})


def normalized_sql(column):
    return f"upper(trim(cast({column} as varchar)))"


def run_check(plan_id, con):
    with open(OUT / f"plan_{plan_id}.json", encoding="utf-8") as handle:
        plan = json.load(handle)

    facts = []
    years_sql = " AND year(crash_date) BETWEEN 2013 AND 2025"
    year_rows = con.execute(
        "SELECT year(crash_date) AS yr, count(*) AS n, min(crash_date), max(crash_date) "
        f"FROM crashes WHERE crash_date IS NOT NULL{years_sql} GROUP BY yr ORDER BY yr"
    ).fetchall()
    year_info = {int(yr): (int(n), str(first), str(last)) for yr, n, first, last in year_rows}

    for yr in YEARS:
        if yr in year_info:
            n, first, last = year_info[yr]
            fact(facts, f"source_rows_{yr}", n)
            fact(facts, f"date_coverage_{yr}", f"{first} through {last}")
            boundary_complete = first == f"{yr}-01-01" and last == f"{yr}-12-31"
            fact(facts, f"observed_calendar_boundaries_{yr}", "full year boundary dates present" if boundary_complete else "boundary dates missing; observed dates cover only part of year")
        else:
            fact(facts, f"source_rows_{yr}", 0)
            fact(facts, f"date_coverage_{yr}", "no rows with a date")
            fact(facts, f"observed_calendar_boundaries_{yr}", "no dated rows")

    year_filter = "year(crash_date) BETWEEN 2013 AND 2025"
    taxi_tests = [f"{normalized_sql(c)} = 'TAXI'" for c in VEHICLE_COLUMNS]
    car_tests = [f"regexp_matches({normalized_sql(c)}, '{CAR_PATTERN}')" for c in VEHICLE_COLUMNS]
    taxi_sql = " OR ".join(taxi_tests)
    car_sql = " OR ".join(car_tests)
    population_sql = f"({taxi_sql}) OR ({car_sql})"
    n_population = con.execute(
        f"SELECT count(*) FROM crashes WHERE {year_filter} AND ({population_sql})"
    ).fetchone()[0]
    fact(facts, "population_rows_2013_2025", int(n_population))

    per_year_pop = con.execute(
        f"SELECT year(crash_date) AS yr, count(*) FROM crashes WHERE {year_filter} "
        f"AND ({population_sql}) GROUP BY yr ORDER BY yr"
    ).fetchall()
    pop_year = {int(y): int(n) for y, n in per_year_pop}
    for yr in YEARS:
        fact(facts, f"population_rows_{yr}", pop_year.get(yr, 0))
    for label, expression in (("taxi", taxi_sql), ("car_proxy", car_sql), ("both_groups", f"({taxi_sql}) AND ({car_sql})")):
        by_year = con.execute(
            f"SELECT year(crash_date), count(*) FROM crashes WHERE {year_filter} AND ({expression}) "
            "GROUP BY 1 ORDER BY 1"
        ).fetchall()
        counts = {int(y): int(n) for y, n in by_year}
        for yr in YEARS:
            fact(facts, f"{label}_crash_rows_{yr}", counts.get(yr, 0))

    for column in VEHICLE_COLUMNS:
        norm = normalized_sql(column)
        missing_expr = (
            f"{column} IS NULL OR {norm} IN "
            "('UNKNOWN','UNK','UNSPECIFIED','UNSPEC','NOT REPORTED','NOT PROVIDED','NOT KNOWN',"
            "'NOT AVAILABLE','N/A','NA','NONE','NULL','NO DATA','') "
            f"OR regexp_matches({norm}, '^(UNKNOWN|UNSPECIFIED|UNSPEC|NOT REPORTED|NOT PROVIDED|NOT KNOWN|NOT AVAILABLE|NO DATA) .+')"
        )
        default_expr = f"regexp_matches({norm}, '^OTHER($| .*)')"
        n_missing = con.execute(
            f"SELECT count(*) FROM crashes WHERE {year_filter} AND ({missing_expr})"
        ).fetchone()[0]
        n_default = con.execute(
            f"SELECT count(*) FROM crashes WHERE {year_filter} AND ({default_expr})"
        ).fetchone()[0]
        fact(facts, f"{column}_missing_rows_before_vehicle_filter_2013_2025", int(n_missing))
        fact(facts, f"{column}_default_other_rows_before_vehicle_filter_2013_2025", int(n_default))
        per_year_missing = con.execute(
            f"SELECT year(crash_date), count(*) FILTER (WHERE {missing_expr}), "
            f"count(*) FROM crashes WHERE {year_filter} GROUP BY 1 ORDER BY 1"
        ).fetchall()
        missing_by_year = {int(y): (int(m), int(n)) for y, m, n in per_year_missing}
        per_year_codes = con.execute(
            f"SELECT year(crash_date), {norm}, count(*) FROM crashes WHERE {year_filter} "
            f"AND ({norm} = 'TAXI' OR regexp_matches({norm}, '{CAR_PATTERN}')) "
            "GROUP BY 1,2 ORDER BY 1,2"
        ).fetchall()
        codes_by_year = {}
        for y, code, n in per_year_codes:
            key = (int(y), "TAXI" if code == "TAXI" else f"CAR_LABEL:{code}")
            codes_by_year[key] = int(n)
        for yr in YEARS:
            missing_n, total_n = missing_by_year.get(yr, (0, 0))
            share = missing_n / total_n if total_n else None
            fact(
                facts,
                f"{column}_missing_share_{yr}",
                "no dated rows" if share is None else f"{share:.6f} ({missing_n}/{total_n})",
            )
            for label in ("TAXI",):
                fact(facts, f"{column}_{label}_rows_{yr}", codes_by_year.get((yr, label), 0))
            car_codes = sorted({key[1] for key in codes_by_year if key[1].startswith("CAR_LABEL:")})
            for code in car_codes:
                fact(facts, f"{column}_{code}_rows_{yr}", codes_by_year.get((yr, code), 0))

    outcome_cols = ["number_of_persons_injured", "number_of_persons_killed"]
    for column in outcome_cols:
        count = con.execute(
            f"SELECT count(*) FROM crashes WHERE {year_filter} AND ({population_sql}) "
            f"AND {column} IS NULL"
        ).fetchone()[0]
        fact(facts, f"{column}_missing_rows_in_population", int(count))
        for group_name, expression in (("taxi", taxi_sql), ("car_proxy", car_sql)):
            by_year = con.execute(
                f"SELECT year(crash_date), count(*) FROM crashes WHERE {year_filter} "
                f"AND ({expression}) AND {column} IS NULL GROUP BY 1 ORDER BY 1"
            ).fetchall()
            counts = {int(y): int(n) for y, n in by_year}
            for yr in YEARS:
                fact(facts, f"{group_name}_{column}_missing_rows_{yr}", counts.get(yr, 0))

    any_outcome_missing = "number_of_persons_injured IS NULL OR number_of_persons_killed IS NULL"
    for group_name, expression in (("taxi", taxi_sql), ("car_proxy", car_sql)):
        by_year = con.execute(
            f"SELECT year(crash_date), count(*) FROM crashes WHERE {year_filter} "
            f"AND ({expression}) AND ({any_outcome_missing}) GROUP BY 1 ORDER BY 1"
        ).fetchall()
        counts = {int(y): int(n) for y, n in by_year}
        for yr in YEARS:
            fact(facts, f"{group_name}_rows_missing_any_person_outcome_{yr}", counts.get(yr, 0))

    complete_outcome = "number_of_persons_injured IS NOT NULL AND number_of_persons_killed IS NOT NULL"
    complete_total = con.execute(
        f"SELECT count(*) FROM crashes WHERE {year_filter} AND ({population_sql}) AND ({complete_outcome})"
    ).fetchone()[0]
    fact(facts, "complete_outcome_population_rows_2013_2025", int(complete_total))
    for group_name, expression in (("taxi", taxi_sql), ("car_proxy", car_sql)):
        by_year = con.execute(
            f"SELECT year(crash_date), count(*) FROM crashes WHERE {year_filter} "
            f"AND ({expression}) AND ({complete_outcome}) GROUP BY 1 ORDER BY 1"
        ).fetchall()
        counts = {int(y): int(n) for y, n in by_year}
        for yr in YEARS:
            fact(facts, f"{group_name}_complete_outcome_crash_rows_{yr}", counts.get(yr, 0))

    with open(OUT / f"check_{plan_id}.csv", "w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=["fact", "value"])
        writer.writeheader()
        writer.writerows(facts)

def main():
    con = duckdb.connect()
    con.execute(f"CREATE VIEW crashes AS SELECT * FROM read_parquet('{PARQUET.as_posix()}')")
    for plan_id in (1, 2):
        run_check(plan_id, con)
    con.close()


if __name__ == "__main__":
    main()
