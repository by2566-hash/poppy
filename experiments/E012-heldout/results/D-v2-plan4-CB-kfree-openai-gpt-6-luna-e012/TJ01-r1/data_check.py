import csv
import json
from pathlib import Path

import duckdb


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "out"
YEARS = range(2013, 2026)


def check(plan_id):
    plan = json.loads((OUT / f"plan_{plan_id}.json").read_text())
    column = "number_of_pedestrians_killed"
    con = duckdb.connect()
    parquet = str(ROOT / "data" / "crashes.parquet")
    rows = con.execute(
        f"""
        WITH source AS (
            SELECT crash_date, {column}
            FROM read_parquet(?)
        ),
        target AS (
            SELECT *, year(crash_date) AS crash_year
            FROM source
            WHERE crash_date >= DATE '2013-01-01'
              AND crash_date < DATE '2026-01-01'
        )
        SELECT crash_year,
               count(*) AS all_crash_rows,
               count(*) FILTER (WHERE {column} IS NULL) AS missing_outcome_rows,
               min(crash_date) AS first_crash_date,
               max(crash_date) AS last_crash_date
        FROM target
        GROUP BY crash_year
        ORDER BY crash_year
        """,
        [parquet],
    ).fetchall()
    null_dates = con.execute(
        "SELECT count(*) FROM read_parquet(?) WHERE crash_date IS NULL", [parquet]
    ).fetchone()[0]
    sentinel_dates = con.execute(
        """
        SELECT count(*) FROM read_parquet(?)
        WHERE crash_date IN (DATE '1900-01-01', DATE '1970-01-01')
        """,
        [parquet],
    ).fetchone()[0]

    result = []

    def add(fact, value):
        result.append({"fact": fact, "value": value})

    all_rows = sum(r[1] for r in rows)
    missing_rows = sum(r[2] for r in rows)
    used_rows = all_rows - missing_rows
    pop_rows = all_rows if plan_id == 2 else used_rows
    add("years_requested", "2013-2025 inclusive; calendar year from crash_date")
    add("population_rows_total", pop_rows)
    add("candidate_crash_rows_total_before_outcome_missingness", all_rows)
    add("number_of_pedestrians_killed_missing_rows_total", missing_rows)
    add("number_of_pedestrians_killed_missing_share_of_candidate_rows", f"{missing_rows / all_rows:.8f}" if all_rows else "NA")
    add("crash_date_missing_rows_in_source_before_year_filter", null_dates)
    add("crash_date_known_sentinel_dates_1900_or_1970_rows_in_source_before_year_filter", sentinel_dates)
    add("crash_date_type_check", "DATE; empty strings, unknown words, and impossible date strings cannot be represented")
    for year in YEARS:
        record = next((r for r in rows if r[0] == year), None)
        year_all = record[1] if record else 0
        year_missing = record[2] if record else 0
        year_used = year_all if plan_id == 2 else year_all - year_missing
        add(f"{year}_population_rows", year_used)
        add(f"{year}_candidate_crash_rows_before_outcome_missingness", year_all)
        add(f"{year}_number_of_pedestrians_killed_missing_rows", year_missing)
        add(f"{year}_number_of_pedestrians_killed_missing_share_of_candidate_rows", f"{year_missing / year_all:.8f}" if year_all else "NA")
        if record:
            first, last = record[3], record[4]
            partial = first.isoformat() != f"{year}-01-01" or last.isoformat() != f"{year}-12-31"
            add(f"{year}_observed_date_range", f"{first.isoformat()} through {last.isoformat()}")
            add(f"{year}_coverage_endpoint_check", "possibly partial based on observed endpoints" if partial else "endpoints span full calendar year")
        else:
            add(f"{year}_observed_date_range", "no rows")
            add(f"{year}_coverage_endpoint_check", "no observed coverage")

    with (OUT / f"check_{plan_id}.csv").open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["fact", "value"])
        writer.writeheader()
        writer.writerows(result)


for identifier in (1, 2):
    check(identifier)
