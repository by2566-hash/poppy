import csv
from pathlib import Path

import duckdb


ROOT = Path(__file__).resolve().parents[1]
OUT = Path(__file__).resolve().parent
PARQUET = str(ROOT / "data" / "crashes.parquet")

OPTIONS = {
    1: None,
    2: "number_of_persons_injured",
    3: "number_of_persons_killed",
}
PLAN_START_YEAR = 2013
PLAN_END_YEAR = 2025

con = duckdb.connect()
for option_id, outcome in OPTIONS.items():
    selected = "crash_date, borough, on_street_name"
    if outcome:
        selected += f", {outcome}"
    source = f"(SELECT {selected} FROM read_parquet('{PARQUET}'))"
    facts = []

    def add(fact, value):
        facts.append((fact, str(value)))

    dates = con.execute(
        f"SELECT MIN(crash_date), MAX(crash_date), COUNT(*) FILTER (WHERE crash_date IS NULL) FROM {source}"
    ).fetchone()
    min_date, max_date, missing_dates = dates
    add("file_first_crash_date", min_date)
    add("file_last_crash_date", max_date)
    add("rows_with_missing_crash_date", missing_dates)

    year_scope = f"YEAR(crash_date) BETWEEN {PLAN_START_YEAR} AND {PLAN_END_YEAR}"
    borough_missing = con.execute(
        f"""
        SELECT COUNT(*) FROM {source}
        WHERE {year_scope} AND (
          borough IS NULL OR TRIM(borough) = '' OR
          UPPER(TRIM(borough)) IN ('UNKNOWN', 'UNKN', 'N/A', 'NA', 'NOT REPORTED', 'UNSPECIFIED', 'NONE', 'NULL', '0') OR
          UPPER(TRIM(borough)) NOT IN ('BRONX', 'BROOKLYN', 'MANHATTAN', 'QUEENS', 'STATEN ISLAND')
        )
        """
    ).fetchone()[0]
    add("borough_missing_unknown_or_invalid_rows_in_plan_years_before_filter", borough_missing)

    base_count = con.execute(
        f"SELECT COUNT(*) FROM {source} WHERE {year_scope} AND UPPER(TRIM(borough)) = 'MANHATTAN'"
    ).fetchone()[0]
    add("manhattan_candidate_population_rows_in_plan_years", base_count)

    street_missing = con.execute(
        f"""
        SELECT COUNT(*) FROM {source}
        WHERE {year_scope} AND UPPER(TRIM(borough)) = 'MANHATTAN' AND (
          on_street_name IS NULL OR TRIM(on_street_name) = '' OR
          UPPER(TRIM(on_street_name)) IN ('UNKNOWN', 'UNKN', 'N/A', 'NA', 'NOT REPORTED', 'UNSPECIFIED', 'NONE', 'NULL', '0')
        )
        """
    ).fetchone()[0]
    add("manhattan_rows_with_missing_unknown_or_placeholder_on_street_name", street_missing)

    outcome_missing = None
    if outcome:
        outcome_missing = con.execute(
            f"""
            SELECT COUNT(*) FROM {source}
            WHERE {year_scope} AND UPPER(TRIM(borough)) = 'MANHATTAN'
              AND on_street_name IS NOT NULL AND TRIM(on_street_name) <> ''
              AND UPPER(TRIM(on_street_name)) NOT IN ('UNKNOWN', 'UNKN', 'N/A', 'NA', 'NOT REPORTED', 'UNSPECIFIED', 'NONE', 'NULL', '0')
              AND {outcome} IS NULL
            """
        ).fetchone()[0]
        add(f"rows_with_missing_{outcome}_among_manhattan_rows_with_usable_street", outcome_missing)

    years = con.execute(
        f"""
        SELECT YEAR(crash_date) AS year,
               MIN(crash_date) AS first_date,
               MAX(crash_date) AS last_date,
               COUNT(*) FILTER (WHERE UPPER(TRIM(borough)) = 'MANHATTAN') AS manhattan_rows,
               COUNT(*) FILTER (
                 WHERE UPPER(TRIM(borough)) = 'MANHATTAN'
                   AND on_street_name IS NOT NULL AND TRIM(on_street_name) <> ''
                   AND UPPER(TRIM(on_street_name)) NOT IN ('UNKNOWN', 'UNKN', 'N/A', 'NA', 'NOT REPORTED', 'UNSPECIFIED', 'NONE', 'NULL', '0')
               ) AS usable_street_rows
               {f", COUNT(*) FILTER (WHERE UPPER(TRIM(borough)) = 'MANHATTAN' AND on_street_name IS NOT NULL AND TRIM(on_street_name) <> '' AND UPPER(TRIM(on_street_name)) NOT IN ('UNKNOWN', 'UNKN', 'N/A', 'NA', 'NOT REPORTED', 'UNSPECIFIED', 'NONE', 'NULL', '0') AND {outcome} IS NOT NULL) AS final_rows" if outcome else ""}
        FROM {source}
        WHERE {year_scope}
        GROUP BY year ORDER BY year
        """
    ).fetchall()
    for row in years:
        year, first_date, last_date, manhattan_rows, usable_street_rows, *extra = row
        add(f"year_{year}_date_coverage", f"{first_date} through {last_date}")
        add(f"year_{year}_manhattan_population_rows", manhattan_rows)
        add(f"year_{year}_rows_with_usable_street_name", usable_street_rows)
        if outcome:
            add(f"year_{year}_final_rows_with_reported_{outcome}", extra[0])

    if min_date is not None:
        add("first_calendar_year_is_partial", min_date.strftime("%Y-%m-%d") != f"{min_date.year}-01-01")
        add("last_calendar_year_is_partial", max_date.strftime("%Y-%m-%d") != f"{max_date.year}-12-31")

    with (OUT / f"check_{option_id}.csv").open("w", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(["fact", "value"])
        writer.writerows(facts)

con.close()
