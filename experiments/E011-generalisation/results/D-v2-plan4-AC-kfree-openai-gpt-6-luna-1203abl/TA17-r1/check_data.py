import csv
import json
from pathlib import Path

import duckdb


ROOT = Path(__file__).resolve().parents[1]
OUT = Path(__file__).resolve().parent
PARQUET = (ROOT / "data" / "crashes.parquet").as_posix()

con = duckdb.connect()
date_rows = con.execute(
    f"""
    SELECT min(crash_date) AS min_date, max(crash_date) AS max_date,
           count(*) FILTER (WHERE crash_date IS NULL) AS missing_date_rows
    FROM read_parquet('{PARQUET}')
    """
).fetchone()
min_date, max_date, missing_date_rows = date_rows

if min_date is None:
    complete_years = []
    first_year = last_year = None
else:
    first_year = min_date.year
    last_year = max_date.year
    complete_years = [
        year
        for year in range(first_year, last_year + 1)
        if (year > first_year or (min_date.month, min_date.day) == (1, 1))
        and (year < last_year or (max_date.month, max_date.day) == (12, 31))
    ]

year_counts = dict(
    con.execute(
        f"""
        SELECT year(crash_date)::INTEGER AS year, count(*)::BIGINT AS rows
        FROM read_parquet('{PARQUET}')
        WHERE crash_date IS NOT NULL
        GROUP BY year(crash_date)
        ORDER BY year
        """
    ).fetchall()
)

complete_rows = sum(year_counts.get(year, 0) for year in complete_years)
complete_year_sql = (
    "crash_date IS NOT NULL AND year(crash_date) IN ("
    + ",".join(map(str, complete_years))
    + ")"
    if complete_years
    else "FALSE"
)
default_date_rows = con.execute(
    f"""
    SELECT count(*) FROM read_parquet('{PARQUET}')
    WHERE {complete_year_sql}
      AND crash_date IN (DATE '0001-01-01', DATE '1900-01-01',
                         DATE '1970-01-01', DATE '9999-12-31')
    """
).fetchone()[0]

outcome_missing = {}
if complete_years:
    missing_injured, missing_killed, missing_either = con.execute(
        f"""
        SELECT
          count(*) FILTER (WHERE number_of_persons_injured IS NULL)::BIGINT,
          count(*) FILTER (WHERE number_of_persons_killed IS NULL)::BIGINT,
          count(*) FILTER (WHERE number_of_persons_injured IS NULL
                             OR number_of_persons_killed IS NULL)::BIGINT
        FROM read_parquet('{PARQUET}')
        WHERE {complete_year_sql}
        """
    ).fetchone()
    outcome_missing = {0: missing_injured, 1: missing_killed, 2: missing_either}

facts_base = [
    ("file_min_crash_date", str(min_date) if min_date is not None else "none"),
    ("file_max_crash_date", str(max_date) if max_date is not None else "none"),
    ("complete_calendar_years", json.dumps(complete_years)),
    ("partial_years", json.dumps([y for y in year_counts if y not in complete_years])),
    ("missing_crash_date_rows_unassignable_to_a_year", int(missing_date_rows)),
    ("crash_date_type_and_invalid_value_note", "Parquet column is DATE; non-date strings/impossible dates cannot be stored as DATE values."),
    ("default_sentinel_dates_in_complete_year_population", int(default_date_rows)),
]
for year, count in year_counts.items():
    facts_base.append((f"rows_in_year_{year}", int(count)))
for year in complete_years:
    facts_base.append((f"population_rows_in_complete_year_{year}", int(year_counts.get(year, 0))))
facts_base.append(("population_rows_in_complete_years", int(complete_rows)))

for option_id in (1, 2, 3):
    facts = list(facts_base)
    if option_id in (2, 3):
        facts.extend(
            [
                ("missing_number_of_persons_injured_rows_in_complete_year_population", int(outcome_missing.get(0, 0))),
                ("missing_number_of_persons_killed_rows_in_complete_year_population", int(outcome_missing.get(1, 0))),
                ("rows_missing_either_casualty_count_in_complete_year_population", int(outcome_missing.get(2, 0))),
            ]
        )
    with (OUT / f"check_{option_id}.csv").open("w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["fact", "value"])
        writer.writerows(facts)

print(f"complete_years={complete_years}; rows={complete_rows}; missing_dates={missing_date_rows}")
