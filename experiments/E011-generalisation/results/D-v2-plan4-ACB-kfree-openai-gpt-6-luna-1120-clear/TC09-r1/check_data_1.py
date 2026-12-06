from pathlib import Path

import duckdb
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "out"
PARQUET = ROOT / "data" / "crashes.parquet"

con = duckdb.connect()
parquet_sql_path = str(PARQUET).replace("'", "''")
con.execute(
    "CREATE VIEW crashes AS SELECT crash_date, crash_time, number_of_persons_killed "
    f"FROM read_parquet('{parquet_sql_path}')"
)

facts = []


def record(fact, value):
    facts.append({"fact": fact, "value": str(value)})


record("planned_years", "2013-2025 inclusive")
record("date_scope", "crash_date from 2013-01-01 through 2025-12-31; date-NULL rows cannot be assigned to a planned year")
date_nulls = con.execute("SELECT count(*) FROM crashes WHERE crash_date IS NULL").fetchone()[0]
record("crash_date_missing_unassignable_rows", date_nulls)

year_stats = con.execute(
    """
    SELECT year(crash_date) AS year,
           count(*) AS dated_rows,
           count(*) FILTER (WHERE crash_time IS NOT NULL) AS recorded_time_rows,
           count(*) FILTER (WHERE crash_time IS NULL) AS missing_time_rows,
           count(*) FILTER (WHERE crash_time = TIME '00:00:00') AS midnight_rows,
           count(*) FILTER (WHERE crash_time IS NOT NULL AND number_of_persons_killed IS NULL) AS missing_killed_rows,
           min(crash_date) AS first_date,
           max(crash_date) AS last_date,
           count(*) FILTER (
             WHERE crash_time IS NOT NULL
               AND (date_part('hour', crash_time) IS NULL
                    OR date_part('hour', crash_time) < 0
                    OR date_part('hour', crash_time) > 23)
           ) AS invalid_hour_rows
    FROM crashes
    WHERE crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01'
    GROUP BY year
    ORDER BY year
    """
).fetchdf()

total = con.execute(
    """
    SELECT count(*) AS dated_rows,
           count(*) FILTER (WHERE crash_time IS NOT NULL) AS recorded_time_rows,
           count(*) FILTER (WHERE crash_time IS NULL) AS missing_time_rows,
           count(*) FILTER (WHERE crash_time = TIME '00:00:00') AS midnight_rows,
           count(*) FILTER (WHERE crash_time IS NOT NULL AND number_of_persons_killed IS NULL) AS missing_killed_rows,
           count(*) FILTER (
             WHERE crash_time IS NOT NULL
               AND (date_part('hour', crash_time) IS NULL
                    OR date_part('hour', crash_time) < 0
                    OR date_part('hour', crash_time) > 23)
           ) AS invalid_hour_rows
    FROM crashes
    WHERE crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01'
    """
).fetchone()
record("all_planned_years.dated_rows_before_time_filter", total[0])
record("all_planned_years.recorded_time_rows_population", total[1])
record("all_planned_years.crash_time_missing_before_filter", total[2])
record("all_planned_years.exact_midnight_candidate_default_rows", total[3])
record("all_planned_years.number_of_persons_killed_missing_in_population", total[4])
record("all_planned_years.invalid_or_impossible_hour_in_population", total[5])
record("crash_time_type_note", "TIME is a typed clock value: blank/unknown strings and impossible times cannot be represented; midnight (00:00) is a valid hour, not treated as a default/missing value")

expected_years = set(range(2013, 2026))
found_years = set(int(year) for year in year_stats["year"])
for year in sorted(expected_years):
    row = year_stats[year_stats["year"] == year]
    if row.empty:
        record(f"year_{year}.rows", 0)
        record(f"year_{year}.coverage", "no dated rows found")
        continue
    r = row.iloc[0]
    record(f"year_{year}.dated_rows_before_time_filter", int(r["dated_rows"]))
    record(f"year_{year}.population_rows_with_recorded_time", int(r["recorded_time_rows"]))
    record(f"year_{year}.crash_time_missing_before_filter", int(r["missing_time_rows"]))
    record(f"year_{year}.exact_midnight_candidate_default_rows", int(r["midnight_rows"]))
    record(f"year_{year}.number_of_persons_killed_missing_in_population", int(r["missing_killed_rows"]))
    record(f"year_{year}.invalid_or_impossible_hour_in_population", int(r["invalid_hour_rows"]))
    first = pd.Timestamp(r["first_date"]).date()
    last = pd.Timestamp(r["last_date"]).date()
    partial = first.isoformat() > f"{year}-01-01" or last.isoformat() < f"{year}-12-31"
    record(f"year_{year}.observed_date_bounds", f"{first} through {last}")
    record(f"year_{year}.calendar_year_partial_by_observed_bounds", "yes" if partial else "no")

pd.DataFrame(facts, columns=["fact", "value"]).to_csv(OUT / "check_1.csv", index=False)
