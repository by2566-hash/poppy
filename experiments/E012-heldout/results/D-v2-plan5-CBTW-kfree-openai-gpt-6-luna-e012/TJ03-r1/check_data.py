import csv
import duckdb
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data" / "crashes.parquet"
OUT = Path(__file__).resolve().parent

con = duckdb.connect()
data_sql_path = str(DATA).replace("'", "''")
con.execute(f"CREATE VIEW crashes AS SELECT crash_date, number_of_persons_killed FROM read_parquet('{data_sql_path}')")

# Checks use only the years and columns named in the initial plans. No death
# values are grouped, counted by value, summed, or used to calculate a result.
date_quality = con.execute("""
    SELECT
      count(*) FILTER (WHERE crash_date IS NULL) AS missing_date_all_rows,
      count(*) FILTER (WHERE crash_date IS NULL OR (crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01')) AS missing_date_or_candidate_rows,
      count(*) FILTER (WHERE crash_date IN (DATE '1900-01-01', DATE '1970-01-01', DATE '9999-12-31')) AS common_sentinel_dates_all_rows
    FROM crashes
""").fetchone()

year_rows = con.execute("""
    SELECT year(crash_date) AS year, count(*) AS rows,
           min(crash_date) AS first_date, max(crash_date) AS last_date
    FROM crashes
    WHERE crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01'
    GROUP BY year(crash_date)
    ORDER BY year
""").fetchall()

outcome_quality = con.execute("""
    SELECT count(*) FILTER (WHERE number_of_persons_killed IS NULL) AS missing_killed,
           count(*) FILTER (WHERE number_of_persons_killed < 0) AS impossible_negative_killed
    FROM crashes
    WHERE crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01'
""").fetchone()

per_year_quality = con.execute("""
    SELECT year(crash_date) AS year,
           count(*) FILTER (WHERE number_of_persons_killed IS NULL) AS missing_killed,
           count(*) AS candidate_crash_rows,
           count(*) FILTER (WHERE number_of_persons_killed IS NOT NULL) AS known_killed_crash_rows,
           count(*) FILTER (WHERE number_of_persons_killed IS NULL)::DOUBLE / count(*) AS missing_killed_share
    FROM crashes
    WHERE crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01'
    GROUP BY year(crash_date)
    ORDER BY year
""").fetchall()

facts = []
def add(fact, value):
    facts.append((fact, str(value)))

add("candidate_years", "2013–2025 inclusive")
add("crash_date_missing_rows_in_file (unassignable to a year)", date_quality[0])
add("common_sentinel_date_rows_in_file (1900-01-01, 1970-01-01, 9999-12-31)", date_quality[2])
add("number_of_persons_killed_missing_rows_in_candidate_years", outcome_quality[0])
add("number_of_persons_killed_impossible_negative_rows_in_candidate_years", outcome_quality[1])
add("candidate_crash_rows_total_2013_2025", sum(row[1] for row in year_rows))
for year, count, first, last in year_rows:
    add(f"candidate_crash_rows_{year}", count)
    add(f"observed_date_range_{year}", f"{first} through {last}")
for year, missing, count, known, share in per_year_quality:
    add(f"number_of_persons_killed_missing_rows_{year}", missing)
    add(f"number_of_persons_killed_missing_share_{year}", f"{share:.8f}")
    add(f"candidate_crash_rows_{year}_for_missingness_denominator", count)
    add(f"final_population_rows_{year}_with_known_killed", known)
for previous, current in zip(per_year_quality, per_year_quality[1:]):
    add(f"change_in_final_population_rows_{previous[0]}_to_{current[0]}", current[3] - previous[3])
add("final_population_rows_total_2013_2025_with_known_killed", sum(row[3] for row in per_year_quality))

first_date = year_rows[0][2] if year_rows else None
last_date = year_rows[-1][3] if year_rows else None
add("2013_boundary_coverage", "partial at start" if first_date and str(first_date) > "2013-01-01" else "includes 2013-01-01" if first_date else "no dates")
add("2025_boundary_coverage", "partial at end" if last_date and str(last_date) < "2025-12-31" else "includes 2025-12-31" if last_date else "no dates")

for plan_id in (1, 2):
    with (OUT / f"check_{plan_id}.csv").open("w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["fact", "value"])
        writer.writerows(facts)
