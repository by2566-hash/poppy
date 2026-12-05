import csv
from pathlib import Path

import duckdb


ROOT = Path(__file__).resolve().parents[1]
DATA = (ROOT / "data" / "crashes.parquet").as_posix().replace("'", "''")
OUT = ROOT / "out"
con = duckdb.connect()

plans = {
    1: ["number_of_persons_injured", "number_of_persons_killed"],
    2: ["number_of_persons_injured", "number_of_persons_killed"],
    3: ["number_of_persons_killed"],
}

for plan_id, outcome_columns in plans.items():
    checks = []

    def add(fact, value):
        checks.append({"fact": fact, "value": value})

    total = con.execute(
        f"SELECT COUNT(*) AS rows, "
        f"COUNT(*) FILTER (WHERE crash_date IS NULL) AS missing_dates, "
        f"COUNT(*) FILTER (WHERE crash_date = DATE '0001-01-01') AS sentinel_dates "
        f"FROM read_parquet('{DATA}')"
    ).fetchone()
    add("all_file_rows", total[0])
    add("crash_date_missing_rows_before_date_filter", total[1])
    add("crash_date_0001-01-01_sentinel_rows", total[2])

    selected = ", ".join(
        f"COUNT(*) FILTER (WHERE {column} IS NULL) AS missing_{i}"
        for i, column in enumerate(outcome_columns)
    )
    complete_outcomes = " AND ".join(
        f"{column} IS NOT NULL" for column in outcome_columns
    )
    by_year = con.execute(
        f"SELECT YEAR(crash_date) AS year, COUNT(*) AS dated_rows, "
        f"MIN(crash_date) AS first_date, MAX(crash_date) AS last_date, {selected}, "
        f"COUNT(*) FILTER (WHERE {complete_outcomes}) AS usable_rows "
        f"FROM read_parquet('{DATA}') WHERE crash_date IS NOT NULL "
        f"GROUP BY YEAR(crash_date) ORDER BY year"
    ).fetchall()

    for row in by_year:
        year, dated_rows, first_date, last_date, *rest = row
        missing = rest[:-1]
        usable = rest[-1]
        add(f"{year}_rows_with_crash_date_before_outcome_filter", dated_rows)
        add(f"{year}_population_rows_after_planned_outcome_filter", usable)
        add(f"{year}_date_span", f"{first_date} through {last_date}")
        partial = first_date.year != year or first_date.month != 1 or first_date.day != 1
        partial = partial or last_date.year != year or last_date.month != 12 or last_date.day != 31
        add(f"{year}_boundary_year_partial_by_observed_date_span", str(partial).lower())
        for i, column in enumerate(outcome_columns):
            add(f"{year}_{column}_missing_rows_before_outcome_filter", missing[i])

    if by_year:
        add("dated_years_covered", f"{by_year[0][0]}-{by_year[-1][0]}")
        add("number_of_dated_calendar_years", len(by_year))

    path = OUT / f"check_{plan_id}.csv"
    with path.open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=["fact", "value"])
        writer.writeheader()
        writer.writerows(checks)

con.close()
