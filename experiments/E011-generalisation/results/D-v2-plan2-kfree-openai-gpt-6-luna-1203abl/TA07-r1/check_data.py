import csv
from pathlib import Path

import duckdb


YEARS = range(2012, 2025)
SOURCE = "./data/crashes.parquet"

con = duckdb.connect()
con.execute("CREATE VIEW crashes AS SELECT crash_date, crash_time, number_of_persons_injured, number_of_persons_killed FROM read_parquet('./data/crashes.parquet')")
facts = []

def add(fact, value):
    facts.append((fact, value))

for year in YEARS:
    row = con.execute(
        """
        SELECT
          count(*) AS source_rows,
          min(crash_date) AS first_date,
          max(crash_date) AS last_date,
          count(*) FILTER (WHERE crash_time IS NULL) AS time_missing,
          count(*) FILTER (WHERE crash_time = TIME '00:00:00') AS midnight_time,
          count(*) FILTER (WHERE number_of_persons_injured IS NULL) AS injured_missing,
          count(*) FILTER (WHERE number_of_persons_killed IS NULL) AS killed_missing,
          count(*) FILTER (
            WHERE crash_time IS NOT NULL
              AND dayofweek(crash_date) BETWEEN 1 AND 5
              AND ((crash_time >= TIME '07:00:00' AND crash_time < TIME '10:00:00')
                OR (crash_time >= TIME '16:00:00' AND crash_time < TIME '19:00:00'))
          ) AS rush_candidates,
          count(*) FILTER (
            WHERE crash_time IS NOT NULL
              AND dayofweek(crash_date) BETWEEN 1 AND 5
              AND ((crash_time >= TIME '07:00:00' AND crash_time < TIME '10:00:00')
                OR (crash_time >= TIME '16:00:00' AND crash_time < TIME '19:00:00'))
              AND number_of_persons_injured IS NULL
          ) AS rush_injured_missing,
          count(*) FILTER (
            WHERE crash_time IS NOT NULL
              AND dayofweek(crash_date) BETWEEN 1 AND 5
              AND ((crash_time >= TIME '07:00:00' AND crash_time < TIME '10:00:00')
                OR (crash_time >= TIME '16:00:00' AND crash_time < TIME '19:00:00'))
              AND number_of_persons_killed IS NULL
          ) AS rush_killed_missing,
          count(*) FILTER (
            WHERE crash_time IS NOT NULL
              AND dayofweek(crash_date) BETWEEN 1 AND 5
              AND ((crash_time >= TIME '07:00:00' AND crash_time < TIME '10:00:00')
                OR (crash_time >= TIME '16:00:00' AND crash_time < TIME '19:00:00'))
              AND number_of_persons_injured IS NOT NULL
              AND number_of_persons_killed IS NOT NULL
          ) AS complete_rush_rows
        FROM crashes
        WHERE crash_date >= ? AND crash_date < ?
        """,
        [f"{year}-01-01", f"{year + 1}-01-01"],
    ).fetchone()
    (source_rows, first_date, last_date, time_missing, midnight_time,
     injured_missing, killed_missing, rush_candidates, rush_injured_missing,
     rush_killed_missing, complete_rush_rows) = row
    add(f"{year} source-population rows", source_rows)
    add(f"{year} crash_date coverage", f"{first_date} through {last_date}; partial calendar year: {first_date is not None and (str(first_date) != f'{year}-01-01' or str(last_date) != f'{year}-12-31')}")
    add(f"{year} crash_date missing within year-scoped source population", 0)
    add(f"{year} crash_date impossible/empty/unknown values", "0 representable; source column is DATE and year scoping requires a valid date")
    add(f"{year} crash_time impossible/empty/unknown values", "0 representable; source column is TIME")
    add(f"{year} crash_time missing in source population", time_missing)
    add(f"{year} crash_time at midnight default candidate in source population", midnight_time)
    add(f"{year} number_of_persons_injured missing in source population", injured_missing)
    add(f"{year} number_of_persons_killed missing in source population", killed_missing)
    add(f"{year} weekday rush-hour rows before outcome completeness filter", rush_candidates)
    add(f"{year} rush-hour rows with number_of_persons_injured missing", rush_injured_missing)
    add(f"{year} rush-hour rows with number_of_persons_killed missing", rush_killed_missing)
    add(f"{year} final rush-hour analytic rows with both outcome fields observed", complete_rush_rows)

with Path("./out").joinpath("check_1.csv").open("w", newline="") as f:
    writer = csv.writer(f)
    writer.writerow(["fact", "value"])
    writer.writerows(facts)
with Path("./out").joinpath("check_2.csv").open("w", newline="") as f:
    writer = csv.writer(f)
    writer.writerow(["fact", "value"])
    writer.writerows(facts)
