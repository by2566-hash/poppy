import csv
from pathlib import Path

import duckdb


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "out"
PARQUET = ROOT / "data" / "crashes.parquet"

PLANS = {
    1: ["number_of_persons_injured", "number_of_persons_killed"],
    2: ["number_of_persons_killed"],
    3: ["number_of_persons_killed"],
}


def check(plan_id, outcome_columns):
    con = duckdb.connect()
    parquet = str(PARQUET).replace("'", "''")
    outcome_not_null = " AND ".join(f'"{column}" IS NOT NULL' for column in outcome_columns)
    rows = []

    def add(fact, value):
        rows.append({"fact": fact, "value": value})

    totals = con.execute(
        f"""SELECT COUNT(*) AS total,
                   COUNT(*) FILTER (WHERE crash_date IS NULL) AS missing_date,
                   COUNT(*) FILTER (WHERE crash_date IN (DATE '1900-01-01', DATE '1970-01-01')) AS default_date
            FROM read_parquet('{parquet}')"""
    ).fetchone()
    add("all_file_rows", totals[0])
    add("crash_date_missing_rows", totals[1])
    add("crash_date_default_rows_1900_or_1970", totals[2])

    outcome_missing = con.execute(
        f"""SELECT {", ".join(f'COUNT(*) FILTER (WHERE "{c}" IS NULL)' for c in outcome_columns)}
            FROM read_parquet('{parquet}') WHERE crash_date IS NOT NULL"""
    ).fetchone()
    for column, count in zip(outcome_columns, outcome_missing):
        add(f"{column}_missing_among_valid_date_rows", count)

    candidate_rows = con.execute(
        f"SELECT COUNT(*) FROM read_parquet('{parquet}') WHERE crash_date IS NOT NULL"
    ).fetchone()[0]
    eligible_rows = con.execute(
        f"SELECT COUNT(*) FROM read_parquet('{parquet}') WHERE crash_date IS NOT NULL AND {outcome_not_null}"
    ).fetchone()[0]
    add("candidate_rows_with_valid_crash_date", candidate_rows)
    add("eligible_rows_after_plan_missing_value_filters", eligible_rows)
    add("rows_excluded_for_missing_planned_outcomes", candidate_rows - eligible_rows)

    annual_missing = ", ".join(
        f'COUNT(*) FILTER (WHERE "{column}" IS NULL) AS missing_{index}'
        for index, column in enumerate(outcome_columns)
    )
    annual = con.execute(
        f"""SELECT EXTRACT(YEAR FROM crash_date)::INTEGER AS year,
                   COUNT(*) AS candidate_rows,
                   COUNT(*) FILTER (WHERE {outcome_not_null}) AS eligible_rows,
                   MIN(crash_date) AS first_observed_date,
                   MAX(crash_date) AS last_observed_date,
                   COUNT(*) FILTER (WHERE crash_date IN (DATE '1900-01-01', DATE '1970-01-01')) AS default_date_rows,
                   {annual_missing}
            FROM read_parquet('{parquet}')
            WHERE crash_date IS NOT NULL
            GROUP BY year ORDER BY year"""
    ).fetchall()
    for annual_row in annual:
        year, candidates, eligible, first_date, last_date, defaults = annual_row[:6]
        add(f"year_{year}_candidate_rows", candidates)
        add(f"year_{year}_eligible_rows", eligible)
        for column, count in zip(outcome_columns, annual_row[6:]):
            add(f"year_{year}_{column}_missing", count)
        add(f"year_{year}_first_observed_date", str(first_date))
        add(f"year_{year}_last_observed_date", str(last_date))
        if defaults:
            add(f"year_{year}_default_date_rows_1900_or_1970", defaults)

    first_year, last_year = annual[0][0], annual[-1][0]
    for year, _, _, first_date, last_date, *_ in annual:
        if year == first_year or year == last_year:
            partial = first_date.strftime("%m-%d") != "01-01" or last_date.strftime("%m-%d") != "12-31"
            add(f"year_{year}_calendar_coverage", "partial observed date range" if partial else "full calendar date range observed")
    add("years_in_file_with_valid_crash_date", f"{first_year}-{last_year}")

    with (OUT / f"check_{plan_id}.csv").open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=["fact", "value"])
        writer.writeheader()
        writer.writerows(rows)
    con.close()


for plan_id, columns in PLANS.items():
    check(plan_id, columns)
