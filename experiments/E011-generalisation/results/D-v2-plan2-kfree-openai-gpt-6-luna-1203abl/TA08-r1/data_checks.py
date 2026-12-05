import csv
from pathlib import Path

import duckdb


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "out"
PARQUET = (ROOT / "data" / "crashes.parquet").as_posix().replace("'", "''")


def run_check(option_id, outcome_columns):
    con = duckdb.connect()
    con.execute(f"CREATE VIEW crashes AS SELECT crash_date{', ' + ', '.join(outcome_columns) if outcome_columns else ''} FROM read_parquet('{PARQUET}')")
    fields = ["crash_date"] + outcome_columns
    null_outcome_filter = " AND ".join(f'"{column}" IS NOT NULL' for column in outcome_columns)
    eligible = "crash_date IS NOT NULL"
    if null_outcome_filter:
        eligible += " AND " + null_outcome_filter

    facts = []

    def add(fact, value):
        facts.append((fact, value))

    summary = con.execute(
        f"""SELECT
            COUNT(*) FILTER (WHERE crash_date IS NOT NULL) AS dated_rows,
            COUNT(*) FILTER (WHERE {eligible}) AS population_rows,
            COUNT(*) FILTER (WHERE crash_date IS NULL) AS missing_dates,
            MIN(crash_date) AS min_date,
            MAX(crash_date) AS max_date,
            COUNT(*) FILTER (WHERE crash_date IN (DATE '0001-01-01', DATE '1900-01-01', DATE '1970-01-01')) AS default_dates
        FROM crashes"""
    ).fetchone()
    dated_rows, population_rows, missing_dates, min_date, max_date, default_dates = summary
    add("rows_with_usable_crash_date", dated_rows)
    add("plan_population_rows_before_year_filter", population_rows)
    add("crash_date_missing_count", missing_dates)
    add("crash_date_missing_share_of_all_rows", (missing_dates / (dated_rows + missing_dates)) if dated_rows + missing_dates else None)
    add("crash_date_default_date_count_0001_1900_1970", default_dates)
    add("observed_min_crash_date", min_date.isoformat() if min_date else "")
    add("observed_max_crash_date", max_date.isoformat() if max_date else "")

    per_year = con.execute(
        f"""SELECT YEAR(crash_date) AS yr,
            COUNT(*) AS rows_with_date,
            COUNT(*) FILTER (WHERE {eligible}) AS population_rows,
            MIN(crash_date) AS first_date,
            MAX(crash_date) AS last_date,
            MIN(MONTH(crash_date)) AS first_month,
            MAX(MONTH(crash_date)) AS last_month
        FROM crashes WHERE crash_date IS NOT NULL GROUP BY YEAR(crash_date) ORDER BY yr"""
    ).fetchall()
    full_years = []
    for yr, rows_with_date, rows_in_population, first_date, last_date, first_month, last_month in per_year:
        full = first_month == 1 and last_month == 12
        if full:
            full_years.append(yr)
        add(f"year_{yr}_rows_with_date", rows_with_date)
        add(f"year_{yr}_plan_population_rows", rows_in_population)
        add(f"year_{yr}_first_date", first_date.isoformat())
        add(f"year_{yr}_last_date", last_date.isoformat())
        add(f"year_{yr}_has_january_and_december_coverage", str(full).lower())
    add("eligible_calendar_years_january_through_december", ",".join(map(str, full_years)))
    full_year_dated_rows = sum(r[1] for r in per_year if r[0] in full_years)
    full_year_population_rows = sum(r[2] for r in per_year if r[0] in full_years)
    add("eligible_years_dated_rows", full_year_dated_rows)
    add("eligible_years_plan_population_rows", full_year_population_rows)
    if outcome_columns:
        year_list = ",".join(str(year) for year in full_years)
        for column in outcome_columns:
            count = con.execute(
                f'SELECT COUNT(*) FROM crashes WHERE YEAR(crash_date) IN ({year_list}) AND "{column}" IS NULL'
            ).fetchone()[0]
            add(f"{column}_missing_count_in_eligible_years", count)
            add(f"{column}_missing_share_of_eligible_year_rows", count / full_year_dated_rows if full_year_dated_rows else None)
        add("eligible_years_rows_excluded_for_missing_outcome_counts", full_year_dated_rows - full_year_population_rows)
        add("eligible_years_share_excluded_for_missing_outcome_counts", (full_year_dated_rows - full_year_population_rows) / full_year_dated_rows if full_year_dated_rows else None)
    add("years_excluded_as_partial_by_boundary_month_check", ",".join(str(r[0]) for r in per_year if r[0] not in full_years))

    with (OUT / f"check_{option_id}.csv").open("w", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(["fact", "value"])
        writer.writerows(facts)
    con.close()


run_check(1, [])
run_check(2, ["number_of_persons_injured", "number_of_persons_killed"])
run_check(3, ["number_of_persons_injured", "number_of_persons_killed"])
