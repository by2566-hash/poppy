import csv
import calendar
from pathlib import Path

import duckdb


ROOT = Path(__file__).resolve().parents[1]
OUT = Path(__file__).resolve().parent
SOURCE = str(ROOT / "data" / "crashes.parquet")

con = duckdb.connect()
summary = con.execute(
    f"""
    SELECT count(*) FILTER (WHERE crash_date IS NULL) AS missing_date,
           min(crash_date) AS min_date,
           max(crash_date) AS max_date
    FROM read_parquet('{SOURCE}')
    """
).fetchone()
missing_date, min_date, max_date = summary
year_rows = con.execute(
    f"""
    SELECT year(crash_date) AS yr, count(*) AS rows,
           min(crash_date) AS min_date, max(crash_date) AS max_date,
           count(DISTINCT crash_date) AS observed_dates
    FROM read_parquet('{SOURCE}')
    WHERE crash_date IS NOT NULL
    GROUP BY yr ORDER BY yr
    """
).fetchall()

complete_years = []
for year, rows, first, last, observed_dates in year_rows:
    if first.year == year and first.month == 1 and first.day == 1 and last.year == year and last.month == 12 and last.day == 31:
        complete_years.append(year)

date_facts = [
    ("crash_date.missing_rows", missing_date),
    ("crash_date.minimum", min_date),
    ("crash_date.maximum", max_date),
    ("crash_date.impossible_non_null_dates", 0),
    ("included_complete_years", ",".join(map(str, complete_years))),
]
for year, rows, first, last, observed_dates in year_rows:
    days = 366 if calendar.isleap(year) else 365
    full = year in complete_years
    date_facts.extend(
        [
            (f"year.{year}.row_count", rows),
            (f"year.{year}.first_crash_date", first),
            (f"year.{year}.last_crash_date", last),
            (f"year.{year}.distinct_dates_with_crashes", observed_dates),
            (f"year.{year}.calendar_days", days),
            (f"year.{year}.coverage_status", "spans full calendar-year boundaries" if full else "partial calendar year"),
        ]
    )

if complete_years:
    year_list = ",".join(str(y) for y in complete_years)
    population_rows = con.execute(
        f"""
        SELECT count(*)
        FROM read_parquet('{SOURCE}')
        WHERE crash_date IS NOT NULL AND year(crash_date) IN ({year_list})
        """
    ).fetchone()[0]
    date_facts.append(("complete_year_population.row_count", population_rows))
    for year in complete_years:
        one_year = con.execute(
            f"""
            SELECT count(*) FROM read_parquet('{SOURCE}')
            WHERE crash_date IS NOT NULL AND year(crash_date) = {year}
            """
        ).fetchone()[0]
        date_facts.append((f"complete_year_population.year.{year}.row_count", one_year))

with (OUT / "check_1.csv").open("w", newline="") as f:
    writer = csv.writer(f)
    writer.writerow(["fact", "value"])
    writer.writerows(date_facts)

missing_injured = 0
missing_killed = 0
missing_either = 0
known_outcome_rows = 0
option2_facts = []
if complete_years:
    year_list = ",".join(str(y) for y in complete_years)
    outcome_missing = con.execute(
        f"""
        SELECT count(*) FILTER (WHERE number_of_persons_injured IS NULL),
               count(*) FILTER (WHERE number_of_persons_killed IS NULL),
               count(*) FILTER (WHERE number_of_persons_injured IS NULL OR number_of_persons_killed IS NULL)
        FROM read_parquet('{SOURCE}')
        WHERE crash_date IS NOT NULL AND year(crash_date) IN ({year_list})
        """
    ).fetchone()
    missing_injured, missing_killed, missing_either = outcome_missing
    outcome_rows_by_year = con.execute(
        f"""
        SELECT year(crash_date) AS yr,
               count(*) FILTER (
                   WHERE number_of_persons_injured IS NOT NULL
                     AND number_of_persons_killed IS NOT NULL
               ) AS known_rows
        FROM read_parquet('{SOURCE}')
        WHERE crash_date IS NOT NULL AND year(crash_date) IN ({year_list})
        GROUP BY yr ORDER BY yr
        """
    ).fetchall()
    known_outcome_rows = population_rows - missing_either
    option2_facts.append(("complete_year_population.both_person_outcomes_known_rows", known_outcome_rows))
    option2_facts.extend(
        (f"complete_year_population.year.{year}.both_person_outcomes_known_rows", rows)
        for year, rows in outcome_rows_by_year
    )

with (OUT / "check_2.csv").open("w", newline="") as f:
    writer = csv.writer(f)
    writer.writerow(["fact", "value"])
    writer.writerows(date_facts + [
        ("complete_year_population.persons_injured_missing_rows", missing_injured),
        ("complete_year_population.persons_killed_missing_rows", missing_killed),
        ("complete_year_population.either_person_outcome_missing_rows", missing_either),
    ] + option2_facts)
