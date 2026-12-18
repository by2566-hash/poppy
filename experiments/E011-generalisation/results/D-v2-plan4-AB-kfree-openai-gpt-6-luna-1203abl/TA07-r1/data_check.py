import csv
from pathlib import Path

import duckdb


DATA = Path("data/crashes.parquet")
OUT = Path("out")
con = duckdb.connect()
source = f"read_parquet('{DATA.as_posix()}')"

# The initial plans define the same eligible crash records. The only outcome
# inspection here is a NULL count for each person-harm field that may be used.
eligible = f"""
    SELECT crash_date, crash_time, number_of_persons_injured,
           number_of_persons_killed
    FROM {source}
    WHERE crash_date IS NOT NULL
      AND crash_time IS NOT NULL
      AND dayofweek(crash_date) BETWEEN 1 AND 5
      AND ((crash_time >= TIME '07:00:00' AND crash_time < TIME '10:00:00')
        OR (crash_time >= TIME '16:00:00' AND crash_time < TIME '19:00:00'))
"""

# Date coverage is checked only for the years represented by crash_date, to
# distinguish full calendar years from partial boundary years.
coverage = con.execute(f"""
    SELECT year(crash_date) AS crash_year,
           min(crash_date) AS first_date,
           max(crash_date) AS last_date
    FROM {source}
    WHERE crash_date IS NOT NULL
    GROUP BY crash_year
    ORDER BY crash_year
""").fetchall()

population = con.execute(f"""
    SELECT year(crash_date) AS crash_year,
           count(*) AS eligible_rows,
           count(*) FILTER (WHERE crash_date IS NULL) AS missing_crash_date,
           count(*) FILTER (WHERE crash_time IS NULL) AS missing_crash_time,
           count(*) FILTER (WHERE crash_date = DATE '1900-01-01'
                             OR crash_date = DATE '1970-01-01') AS default_date_rows,
           count(*) FILTER (WHERE crash_time = TIME '00:00:00') AS midnight_rows,
           count(*) FILTER (WHERE number_of_persons_injured IS NULL)
             AS missing_injured_rows,
           count(*) FILTER (WHERE number_of_persons_killed IS NULL)
             AS missing_killed_rows,
           count(*) FILTER (WHERE number_of_persons_injured IS NULL
                             OR number_of_persons_killed IS NULL)
             AS rows_missing_any_harm_field
    FROM ({eligible}) AS e
    GROUP BY crash_year
    ORDER BY crash_year
""").fetchall()

coverage_by_year = {row[0]: row[1:] for row in coverage}
facts = []
facts.append(("eligible weekday rush-hour crash rows across all represented years", str(sum(row[1] for row in population))))
for year, first, last in coverage:
    facts.extend([
        (f"file coverage year {year} first crash_date", str(first)),
        (f"file coverage year {year} last crash_date", str(last)),
        (f"file coverage year {year} partial calendar year",
         str(first.year != year or first.month != 1 or first.day != 1
             or last.year != year or last.month != 12 or last.day != 31).lower()),
    ])

for row in population:
    (year, n, missing_date, missing_time, default_dates, midnight,
     missing_injured, missing_killed, missing_any) = row
    first, last = coverage_by_year[year]
    facts.extend([
        (f"eligible weekday rush-hour crash rows in {year}", str(n)),
        (f"eligible rows in {year} with missing crash_date", str(missing_date)),
        (f"eligible rows in {year} with missing crash_time", str(missing_time)),
        (f"eligible rows in {year} with default date 1900-01-01 or 1970-01-01", str(default_dates)),
        (f"eligible rows in {year} with default midnight crash_time", str(midnight)),
        (f"eligible rows in {year} with missing number_of_persons_injured", str(missing_injured)),
        (f"eligible rows in {year} with missing number_of_persons_killed", str(missing_killed)),
        (f"eligible rows in {year} missing either summed harm field", str(missing_any)),
        (f"eligible-row date span in {year}", f"{first} through {last}"),
    ])

for plan_id in (1, 2):
    with (OUT / f"check_{plan_id}.csv").open("w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["fact", "value"])
        writer.writerows(facts)
