import csv
import json
from pathlib import Path

import duckdb


ROOT = Path(__file__).resolve().parents[1]
DATA = str(ROOT / "data" / "crashes.parquet")
OUT = ROOT / "out"
con = duckdb.connect()

# The initial plans concern all calendar years in the file. Inspect only the
# date, borough, and motorist injury/death fields named in those plans.
coverage = con.execute(
    f"""
    SELECT year(crash_date) AS yr, min(crash_date) AS first_date,
           max(crash_date) AS last_date, count(*) AS all_rows
    FROM read_parquet('{DATA}')
    GROUP BY yr ORDER BY yr
    """
).fetchall()

rows = []
years = [r[0] for r in coverage]
for yr, first_date, last_date, count_all in coverage:
    full_start = f"{yr}-01-01"
    full_end = f"{yr}-12-31"
    partial = first_date.isoformat() != full_start or last_date.isoformat() != full_end
    years_sql = f"year(crash_date) = {yr}"
    by_year = con.execute(
        f"""
        SELECT
          count(*) FILTER (WHERE upper(trim(coalesce(borough, ''))) IN ('BRONX','MANHATTAN')) AS target_rows,
          count(*) FILTER (WHERE upper(trim(coalesce(borough, ''))) IN ('BRONX','MANHATTAN')
                           AND number_of_motorist_injured IS NOT NULL
                           AND number_of_motorist_killed IS NOT NULL) AS target_rows_complete_outcomes,
          count(*) FILTER (WHERE upper(trim(coalesce(borough, ''))) = 'BRONX') AS bronx_rows,
          count(*) FILTER (WHERE upper(trim(coalesce(borough, ''))) = 'MANHATTAN') AS manhattan_rows,
          count(*) FILTER (WHERE upper(trim(coalesce(borough, ''))) IN ('BRONX','MANHATTAN')
                           AND number_of_motorist_injured IS NULL) AS injured_missing,
          count(*) FILTER (WHERE upper(trim(coalesce(borough, ''))) IN ('BRONX','MANHATTAN')
                           AND number_of_motorist_killed IS NULL) AS killed_missing,
          count(*) FILTER (WHERE borough IS NULL OR trim(borough) = ''
                           OR upper(trim(borough)) IN ('UNKNOWN','UNSPECIFIED','N/A','NA','NULL')
                           OR upper(trim(borough)) NOT IN ('BRONX','MANHATTAN','BROOKLYN','QUEENS','STATEN ISLAND')) AS borough_missing_or_invalid
        FROM read_parquet('{DATA}') WHERE {years_sql}
        """
    ).fetchone()
    rows.append((yr, first_date.isoformat(), last_date.isoformat(), count_all, partial, *by_year))

facts = []
facts.append(("years_covered", ", ".join(map(str, years))))
facts.append(("calendar_year_coverage_by_year", json.dumps([
    {"year": r[0], "first_crash_date": r[1], "last_crash_date": r[2], "all_borough_rows": r[3], "partial_year": r[4]}
    for r in rows
], separators=(",", ":"))))
for r in rows:
    yr, first_date, last_date, all_rows, partial, target, target_complete, bronx, manhattan, injured_missing, killed_missing, borough_bad = r
    facts.append((f"plan_population_rows_{yr}_Bronx_or_Manhattan_before_outcome_missing_filter", target))
    facts.append((f"plan_population_rows_{yr}_Bronx_or_Manhattan_with_both_outcome_fields_present", target_complete))
    facts.append((f"plan_population_rows_{yr}_Bronx_with_both_outcome_fields_present", bronx))
    facts.append((f"plan_population_rows_{yr}_Manhattan_with_both_outcome_fields_present", manhattan))
    facts.append((f"borough_missing_unknown_or_invalid_rows_{yr}_before_borough_filter_all_year_rows", borough_bad))
    facts.append((f"number_of_motorist_injured_missing_rows_{yr}_within_Bronx_or_Manhattan", injured_missing))
    facts.append((f"number_of_motorist_killed_missing_rows_{yr}_within_Bronx_or_Manhattan", killed_missing))

complete_year_rows = [r for r in rows if r[0] not in (min(years), max(years))]
for label, start, end in (("all_years", min(years), max(years)), ("complete_years_2013_to_2025", 2013, 2025)):
    selected = [r for r in rows if start <= r[0] <= end]
    n_invalid = sum(r[11] for r in selected)
    n_all = sum(r[3] for r in selected)
    facts.append((f"borough_missing_unknown_or_invalid_rows_{label}_all_rows", n_invalid))
    facts.append((f"borough_missing_unknown_or_invalid_share_{label}_all_rows", n_invalid / n_all if n_all else 0))

with (OUT / "check_1.csv").open("w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["fact", "value"])
    w.writerows(facts)
with (OUT / "check_2.csv").open("w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["fact", "value"])
    w.writerows(facts)
