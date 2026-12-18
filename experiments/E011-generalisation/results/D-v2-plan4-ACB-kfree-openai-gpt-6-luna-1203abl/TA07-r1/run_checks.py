import csv
import json
from pathlib import Path

import duckdb


ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data" / "crashes.parquet"
OUT = ROOT / "out"
con = duckdb.connect()
data_path = str(DATA).replace("'", "''")
con.execute(f"CREATE VIEW crashes AS SELECT crash_date, crash_time, number_of_persons_injured, number_of_persons_killed FROM read_parquet('{data_path}')")

coverage = con.execute(
    """SELECT min(crash_date), max(crash_date), count(*) AS n,
              count(*) FILTER (WHERE crash_date IS NULL) AS missing_dates
       FROM crashes"""
).fetchone()
year_rows = con.execute(
    """SELECT year(crash_date) AS yr, min(crash_date) AS first_date,
              max(crash_date) AS last_date, count(*) AS n
       FROM crashes WHERE crash_date IS NOT NULL GROUP BY yr ORDER BY yr"""
).fetchall()
years = [row[0] for row in year_rows]
first_year, last_year = min(years), max(years)
candidate_years = list(range(first_year, last_year + 1))

facts = {}
facts["file_rows_total"] = coverage[2]
facts["rows_with_missing_crash_date_unassignable_to_calendar_year"] = coverage[3]
facts["date_coverage_min"] = str(coverage[0])
facts["date_coverage_max"] = str(coverage[1])
facts["candidate_calendar_years"] = ",".join(map(str, candidate_years))

for yr, first, last, n in year_rows:
    facts[f"year_{yr}_all_valid_date_rows"] = n
    facts[f"year_{yr}_first_recorded_date"] = str(first)
    facts[f"year_{yr}_last_recorded_date"] = str(last)
    is_partial = first > first.replace(month=1, day=1) or last < last.replace(month=12, day=31)
    facts[f"year_{yr}_partial_calendar_coverage_by_observed_date_range"] = str(bool(is_partial)).lower()
    sentinel_dates = con.execute(
        """SELECT count(*) FROM crashes WHERE year(crash_date) = ?
           AND crash_date IN (DATE '0001-01-01', DATE '1900-01-01', DATE '1970-01-01')""",
        [yr],
    ).fetchone()[0]
    facts[f"year_{yr}_crash_date_common_sentinel_rows"] = sentinel_dates

# For candidate years, check crash-time quality before applying the rush-hour filter.
time_quality = con.execute(
    """SELECT year(crash_date) AS yr,
              count(*) FILTER (WHERE crash_time IS NULL) AS missing_time,
              count(*) FILTER (WHERE crash_time = TIME '00:00:00') AS midnight_time,
              count(*) FILTER (WHERE crash_time IS NOT NULL AND
                 (hour(crash_time) < 0 OR hour(crash_time) > 23)) AS impossible_time
       FROM crashes WHERE crash_date IS NOT NULL
       GROUP BY yr ORDER BY yr"""
).fetchall()
for yr, missing, midnight, impossible in time_quality:
    facts[f"year_{yr}_crash_time_missing_or_unknown_rows"] = missing
    facts[f"year_{yr}_crash_time_default_midnight_rows"] = midnight
    facts[f"year_{yr}_crash_time_impossible_rows"] = impossible

rush_counts = con.execute(
    """SELECT year(crash_date) AS yr, count(*) AS n
       FROM crashes
       WHERE crash_date IS NOT NULL AND crash_time IS NOT NULL
         AND ((hour(crash_time) BETWEEN 7 AND 9) OR (hour(crash_time) BETWEEN 16 AND 18))
       GROUP BY yr ORDER BY yr"""
).fetchall()
rush_by_year = dict(rush_counts)
for yr in candidate_years:
    facts[f"year_{yr}_valid_date_time_rush_hour_rows_before_outcome_missing_filter"] = rush_by_year.get(yr, 0)

outcome_missing = con.execute(
    """SELECT year(crash_date) AS yr,
              count(*) FILTER (WHERE number_of_persons_injured IS NULL),
              count(*) FILTER (WHERE number_of_persons_killed IS NULL),
              count(*) FILTER (WHERE number_of_persons_injured IS NULL OR number_of_persons_killed IS NULL)
       FROM crashes WHERE crash_date IS NOT NULL AND crash_time IS NOT NULL
         AND ((hour(crash_time) BETWEEN 7 AND 9) OR (hour(crash_time) BETWEEN 16 AND 18))
       GROUP BY yr ORDER BY yr"""
).fetchall()
missing_by_year = {row[0]: row[1:] for row in outcome_missing}
for yr in candidate_years:
    injured_missing, killed_missing, either_missing = missing_by_year.get(yr, (0, 0, 0))
    facts[f"year_{yr}_rush_hour_number_of_persons_injured_missing_rows"] = injured_missing
    facts[f"year_{yr}_rush_hour_number_of_persons_killed_missing_rows"] = killed_missing
    facts[f"year_{yr}_rush_hour_either_outcome_missing_rows"] = either_missing
    facts[f"year_{yr}_rush_hour_complete_outcome_rows"] = rush_by_year.get(yr, 0) - either_missing
facts["all_years_rush_hour_number_of_persons_injured_missing_rows"] = sum(row[1] for row in outcome_missing)
facts["all_years_rush_hour_number_of_persons_killed_missing_rows"] = sum(row[2] for row in outcome_missing)
facts["all_years_rush_hour_either_outcome_missing_rows"] = sum(row[3] for row in outcome_missing)

for plan_id in (1, 2):
    with (OUT / f"check_{plan_id}.csv").open("w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["fact", "value"])
        writer.writerows(facts.items())

print(json.dumps(facts, indent=2))
